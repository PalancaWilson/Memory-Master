"""BFS (explorar) e A* (usar memória) do bot."""

from collections import deque
import time


def _vizinhos(posicao, posicoes_livres):
    """Vizinhos de 'posicao' em cima, baixo, esquerda, direita."""
    linha, coluna = posicao
    vizinhos = []
    for deslocamento_linha, deslocamento_coluna in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        posicao_vizinha = (linha + deslocamento_linha, coluna + deslocamento_coluna)
        if posicao_vizinha in posicoes_livres:
            vizinhos.append(posicao_vizinha)
    return vizinhos


def _par_conhecido(posicoes_livres, memoria):
    """Procura duas posições livres com o mesmo símbolo na memória."""
    vistos_por_simbolo = {}
    for posicao in posicoes_livres:
        simbolo = memoria.get(posicao)
        if simbolo is None:
            continue
        if simbolo in vistos_por_simbolo:
            return vistos_por_simbolo[simbolo], posicao
        vistos_por_simbolo[simbolo] = posicao
    return None


def bfs_ordem_exploracao(tabuleiro, memoria, inicio=None):
    """BFS: visita as posições livres por camadas."""
    inicio_tempo = time.perf_counter()
    posicoes_livres = tabuleiro.posicoes_livres()
    conjunto_livres = set(posicoes_livres)
    posicoes_desconhecidas = [posicao for posicao in posicoes_livres if posicao not in memoria]

    if inicio is None:
        if posicoes_desconhecidas:
            inicio = posicoes_desconhecidas[0]
        else:
            inicio = posicoes_livres[0] if posicoes_livres else None

    ordem_visita = []
    posicoes_visitadas = set()
    fila_exploracao = deque()
    if inicio in conjunto_livres:
        fila_exploracao.append(inicio)
        posicoes_visitadas.add(inicio)

    while fila_exploracao:
        posicao_atual = fila_exploracao.popleft()
        ordem_visita.append(posicao_atual)
        for posicao_vizinha in _vizinhos(posicao_atual, conjunto_livres):
            if posicao_vizinha not in posicoes_visitadas:
                posicoes_visitadas.add(posicao_vizinha)
                fila_exploracao.append(posicao_vizinha)

    # Inclui posições isoladas (sem vizinhos livres)
    for posicao in posicoes_livres:
        if posicao not in posicoes_visitadas:
            ordem_visita.append(posicao)

    metricas = {
        "algoritmo": "BFS",
        "nos_expandidos": len(ordem_visita),
        "total_livres": len(posicoes_livres),
        "desconhecidas": len(posicoes_desconhecidas),
        "tempo_ms": round((time.perf_counter() - inicio_tempo) * 1000, 4),
    }
    return ordem_visita, metricas


def escolher_jogada_bfs(estado, bot_id="bot"):
    """BFS explorador: prefere revelar duas cartas desconhecidas."""
    memoria = estado.memoria_bots.get(bot_id, {})
    ordem_visita, metricas = bfs_ordem_exploracao(estado.tabuleiro, memoria)
    if len(ordem_visita) < 2:
        return None, {**metricas, "motivo": "poucas_posicoes_livres"}

    posicoes_desconhecidas = [posicao for posicao in ordem_visita if posicao not in memoria]
    if len(posicoes_desconhecidas) >= 2:
        jogada = (posicoes_desconhecidas[0], posicoes_desconhecidas[1])
        motivo = "exploracao_desconhecidas"
    elif len(posicoes_desconhecidas) == 1:
        primeira_posicao = posicoes_desconhecidas[0]
        segunda_posicao = next(
            (posicao for posicao in ordem_visita if posicao != primeira_posicao), None
        )
        jogada = (primeira_posicao, segunda_posicao)
        motivo = "uma_desconhecida"
    else:
        par_conhecido = _par_conhecido(ordem_visita, memoria)
        jogada = par_conhecido if par_conhecido else (ordem_visita[0], ordem_visita[1])
        motivo = "par_conhecido_na_memoria" if par_conhecido else "fallback_livres"

    return jogada, {
        **metricas,
        "motivo": motivo,
        "jogada": jogada,
        "memoria_tamanho": len(memoria),
    }


def _heuristica_astar(posicao, tabuleiro, memoria, simbolo_alvo=None):
    """h: 0 = fecha par, 1 = desconhecida, 2 = conhecida sem par."""
    simbolo = memoria.get(posicao)
    if simbolo is not None and simbolo == simbolo_alvo:
        return 0
    if simbolo is None:
        return 1
    return 2


def astar_ranking(tabuleiro, memoria, simbolo_alvo=None):
    """A*: ordena posições por f = g + h (menor primeiro)."""
    inicio_tempo = time.perf_counter()
    posicoes_livres = tabuleiro.posicoes_livres()
    ranking = []
    for posicao in posicoes_livres:
        custo_g = 0 if posicao not in memoria else 1
        custo_h = _heuristica_astar(posicao, tabuleiro, memoria, simbolo_alvo)
        ranking.append({
            "pos": posicao,
            "g": custo_g,
            "h": custo_h,
            "f": round(custo_g + custo_h, 4),
        })
    ranking.sort(key=lambda entrada: (entrada["f"], entrada["pos"]))

    metricas = {
        "algoritmo": "A*",
        "nos_expandidos": len(ranking),
        "total_livres": len(posicoes_livres),
        "simbolo_alvo": simbolo_alvo,
        "tempo_ms": round((time.perf_counter() - inicio_tempo) * 1000, 4),
    }
    return ranking, metricas


def escolher_jogada_astar(estado, bot_id="bot"):
    """A* memorioso: joga par conhecido ou usa crenças para escolher o par."""
    memoria = estado.memoria_bots.get(bot_id, {})
    posicoes_livres = estado.tabuleiro.posicoes_livres()
    ranking, metricas = astar_ranking(estado.tabuleiro, memoria)
    if len(ranking) < 2:
        return None, {**metricas, "motivo": "poucas_posicoes_livres"}

    par_conhecido = _par_conhecido(posicoes_livres, memoria)
    if par_conhecido:
        informacao = {
            **metricas,
            "motivo": "par_conhecido",
            "jogada": par_conhecido,
            "probabilidade_par": 1.0,
            "memoria_tamanho": len(memoria),
            "primeira_carta_conhecida": True,
        }
        return par_conhecido, informacao

    from agents.planning import planejar_jogada

    (primeira_posicao, segunda_posicao), informacao_plano = planejar_jogada(estado, bot_id=bot_id)
    return (primeira_posicao, segunda_posicao), {
        **metricas,
        "planeamento": "estados",
        "motivo": informacao_plano["motivo"],
        "jogada": (primeira_posicao, segunda_posicao),
        "probabilidade_par": informacao_plano["probabilidade_par"],
        "custo_estimado": informacao_plano["custo_estimado"],
        "profundidade": informacao_plano["profundidade"],
        "nos_expandidos": informacao_plano["nos_expandidos"],
        "memoria_tamanho": len(memoria),
        "primeira_carta_conhecida": informacao_plano["primeira_carta_conhecida"],
    }


def comparar_bfs_astar(estado, bot_id="bot"):
    """Compara BFS e A* no mesmo estado (sem alterar o tabuleiro)."""
    jogada_bfs, informacao_bfs = escolher_jogada_bfs(estado, bot_id=bot_id)
    jogada_astar, informacao_astar = escolher_jogada_astar(estado, bot_id=bot_id)
    return {
        "bfs": {"jogada": jogada_bfs, **informacao_bfs},
        "astar": {"jogada": jogada_astar, **informacao_astar},
    }