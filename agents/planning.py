"""A* sobre estados: planeia várias jogadas com feixe limitado (Palanca)."""

import heapq
import itertools
import math
import time

from agents.belief import FATOR_INFORMACAO, construir_crencas, probabilidade_par


FATOR_ERRO = 0.6
LARGURA_FEIXE = 10
PROFUNDIDADE_MAXIMA = 3
LIMITE_CANDIDATOS = 8


class _TabuleiroVista:
    """Só as chaves das posições; não guarda símbolos ocultos."""
    def __init__(self, posicoes, n_pares, dificuldade):
        self.cartas = {posicao: None for posicao in posicoes}
        self.n_pares = n_pares
        self.dificuldade = dificuldade


class _EstadoVista:
    """Vista mínima para reutilizar a propagação de crenças."""
    def __init__(self, estado, posicoes, memoria, bot_id):
        self.tabuleiro = _TabuleiroVista(
            posicoes, estado.tabuleiro.n_pares, getattr(estado.tabuleiro, "dificuldade", 1)
        )
        self.memoria_bots = {bot_id: memoria}


def _crencas_no(estado, posicoes, memoria, bot_id):
    return construir_crencas(_EstadoVista(estado, posicoes, memoria, bot_id), bot_id=bot_id)


def _pares_conhecidos(posicoes, memoria):
    """Conta pares certos disjuntos na memória."""
    vistos_por_simbolo = {}
    pares = 0
    for posicao in posicoes:
        simbolo = memoria.get(posicao)
        if simbolo is None:
            continue
        if simbolo in vistos_por_simbolo:
            pares += 1
            vistos_por_simbolo.pop(simbolo)
        else:
            vistos_por_simbolo[simbolo] = posicao
    return pares


def _heuristica_admissivel(posicoes, memoria):
    """Limite inferior de jogadas: pares certos + desconhecidas / 2."""
    pares_certos = _pares_conhecidos(posicoes, memoria)
    incognitas = len(posicoes) - 2 * pares_certos
    return pares_certos + math.ceil(incognitas / 2)


def _candidatos(posicoes, memoria, dominios, limite_candidatos):
    """Avalia pares por utilidade (acerto + informação) e fica com os melhores."""
    avaliados = []
    for primeira_posicao, segunda_posicao in itertools.combinations(posicoes, 2):
        probabilidade = probabilidade_par(dominios, primeira_posicao, segunda_posicao)
        cartas_novas = int(primeira_posicao not in memoria) + int(segunda_posicao not in memoria)
        utilidade = probabilidade + FATOR_INFORMACAO * cartas_novas
        avaliados.append((utilidade, probabilidade, (primeira_posicao, segunda_posicao)))
    avaliados.sort(key=lambda entrada: (-entrada[0], entrada[2]))
    return avaliados[:limite_candidatos]


def planejar_jogada(estado, bot_id="bot", largura_feixe=LARGURA_FEIXE,
                    profundidade_maxima=PROFUNDIDADE_MAXIMA):
    """A* com feixe: devolve a primeira jogada do melhor plano encontrado."""
    inicio_tempo = time.perf_counter()
    memoria_inicial = dict(estado.memoria_bots.get(bot_id, {}))
    posicoes_iniciais = tuple(sorted(estado.tabuleiro.posicoes_livres()))
    if len(posicoes_iniciais) < 2:
        return None, {"algoritmo": "A*", "motivo": "poucas_posicoes_livres", "nos_expandidos": 0}

    nos_expandidos = 0
    ordem_insercao = itertools.count()
    fila = [(0.0, next(ordem_insercao), posicoes_iniciais, memoria_inicial, 0.0, 0, None, 0.0)]
    melhor_no = None
    limite_nos = largura_feixe * profundidade_maxima * 4

    while fila and nos_expandidos < limite_nos:
        _, _, posicoes, memoria, custo_g, profundidade, primeiro_passo, probabilidade_passo = heapq.heappop(fila)
        nos_expandidos += 1
        h = _heuristica_admissivel(posicoes, memoria)
        f = custo_g + h
        if primeiro_passo is not None and (melhor_no is None or f < melhor_no[0]):
            melhor_no = (f, primeiro_passo, probabilidade_passo, profundidade)
        if not posicoes or profundidade >= profundidade_maxima:
            continue

        dominios = _crencas_no(estado, posicoes, memoria, bot_id)
        melhores_candidatos = _candidatos(posicoes, memoria, dominios, LIMITE_CANDIDATOS)
        for utilidade, probabilidade, (primeira_posicao, segunda_posicao) in melhores_candidatos:
            posicoes_filhas = tuple(posicao for posicao in posicoes if posicao not in (primeira_posicao, segunda_posicao))
            memoria_filha = dict(memoria)
            custo_passo = 1 + FATOR_ERRO * (1 - min(utilidade, 1.0))
            custo_filho = custo_g + custo_passo
            passo_atual = primeiro_passo if primeiro_passo is not None else (primeira_posicao, segunda_posicao)
            probabilidade_atual = probabilidade_passo if primeiro_passo is not None else probabilidade
            h_filho = _heuristica_admissivel(posicoes_filhas, memoria_filha)
            heapq.heappush(fila, (
                custo_filho + h_filho,
                next(ordem_insercao),
                posicoes_filhas,
                memoria_filha,
                custo_filho,
                profundidade + 1,
                passo_atual,
                probabilidade_atual,
            ))
        fila = heapq.nsmallest(largura_feixe, fila)

    _, jogada, probabilidade, profundidade_atingida = melhor_no
    primeira_posicao = jogada[0]
    if probabilidade >= 1.0:
        motivo = "par_conhecido"
    elif primeira_posicao in memoria_inicial:
        motivo = "tentativa_completar_par"
    else:
        motivo = "exploracao_heuristica"
    return jogada, {
        "algoritmo": "A*",
        "planeamento": "estados",
        "motivo": motivo,
        "jogada": jogada,
        "probabilidade_par": round(probabilidade, 4),
        "custo_estimado": round(melhor_no[0], 4),
        "profundidade": profundidade_atingida,
        "nos_expandidos": nos_expandidos,
        "tempo_ms": round((time.perf_counter() - inicio_tempo) * 1000, 4),
        "memoria_tamanho": len(memoria_inicial),
        "primeira_carta_conhecida": primeira_posicao in memoria_inicial,
    }
