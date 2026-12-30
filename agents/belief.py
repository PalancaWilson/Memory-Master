"""Crenças sobre cartas ocultas, usando só memória + restrições do CSP."""

import itertools
import math
import time


FATOR_INFORMACAO = 0.05


def _universo_simbolos(tabuleiro, memoria):
    """Símbolos possíveis no tabuleiro (padrão, ou os vistos em memoria)."""
    simbolos_padrao = [chr(0x2660 + indice) for indice in range(tabuleiro.n_pares)]
    if any(simbolo not in simbolos_padrao for simbolo in memoria.values()):
        return sorted(set(memoria.values()))
    return simbolos_padrao


def _posicoes_em_conflito(posicao, todas_posicoes, dificuldade):
    """Posições que não podem ter o mesmo símbolo que 'posicao'."""
    linha, coluna = posicao
    if dificuldade >= 3:
        return [
            outra for outra in todas_posicoes
            if outra != posicao and (outra[0] == linha or outra[1] == coluna)
        ]
    if dificuldade >= 2:
        return [
            (linha + deslocamento_linha, coluna + deslocamento_coluna)
            for deslocamento_linha, deslocamento_coluna in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if (linha + deslocamento_linha, coluna + deslocamento_coluna) in todas_posicoes
        ]
    return []


def _propagar_contagem(dominios, posicoes_ocultas, memoria, simbolos):
    """Cada símbolo existe exatamente 2 vezes; reduz os domínios."""
    alterado = False
    contagem_conhecida = {}
    for simbolo in memoria.values():
        contagem_conhecida[simbolo] = contagem_conhecida.get(simbolo, 0) + 1

    for simbolo in simbolos:
        falta = 2 - contagem_conhecida.get(simbolo, 0)
        if falta <= 0:
            for posicao in posicoes_ocultas:
                if simbolo in dominios[posicao]:
                    dominios[posicao].discard(simbolo)
                    alterado = True
        else:
            candidatos = [posicao for posicao in posicoes_ocultas if simbolo in dominios[posicao]]
            if len(candidatos) == falta:
                for posicao in candidatos:
                    if dominios[posicao] != {simbolo}:
                        dominios[posicao] = {simbolo}
                        alterado = True
    return alterado


def _revizar(dominios, posicao_a, posicao_b):
    """AC-3: retira de A símbolos sem apoio possível em B."""
    alterado = False
    for simbolo in list(dominios[posicao_a]):
        if all(outro == simbolo for outro in dominios[posicao_b]):
            dominios[posicao_a].discard(simbolo)
            alterado = True
    return alterado


def construir_crencas(estado, bot_id="bot"):
    """Devolve para cada posição o conjunto de símbolos ainda possíveis."""
    todas_posicoes = list(estado.tabuleiro.cartas.keys())
    dificuldade = getattr(estado.tabuleiro, "dificuldade", 1)
    memoria = estado.memoria_bots.get(bot_id, {})
    simbolos = _universo_simbolos(estado.tabuleiro, memoria)
    posicoes_ocultas = [posicao for posicao in todas_posicoes if posicao not in memoria]

    dominios = {
        posicao: set(memoria[posicao]) if posicao in memoria else set(simbolos)
        for posicao in todas_posicoes
    }

    pares_conflito = []
    for posicao in todas_posicoes:
        for outra_posicao in _posicoes_em_conflito(posicao, todas_posicoes, dificuldade):
            pares_conflito.append((posicao, outra_posicao))

    for _ in range(50):
        alterado = _propagar_contagem(dominios, posicoes_ocultas, memoria, simbolos)
        for posicao_a, posicao_b in pares_conflito:
            if _revizar(dominios, posicao_a, posicao_b):
                alterado = True
        if not alterado:
            break
    return dominios


def probabilidade_par(dominios, primeira_posicao, segunda_posicao):
    """Estima a probabilidade de duas posições terem o mesmo símbolo."""
    if primeira_posicao not in dominios or segunda_posicao not in dominios:
        return 0.0

    primeiro_dominio = dominios[primeira_posicao]
    segundo_dominio = dominios[segunda_posicao]
    if len(primeiro_dominio) == 1 and len(segundo_dominio) == 1:
        return 1.0 if primeiro_dominio == segundo_dominio else 0.0

    if len(primeiro_dominio) == 1 or len(segundo_dominio) == 1:
        simbolo_conhecido = next(iter(primeiro_dominio if len(primeiro_dominio) == 1 else segundo_dominio))
        if simbolo_conhecido not in (segundo_dominio if len(primeiro_dominio) == 1 else primeiro_dominio):
            return 0.0
        candidatos = [
            posicao for posicao, dominio in dominios.items()
            if len(dominio) > 1 and simbolo_conhecido in dominio
        ]
        if not candidatos:
            return 0.0
        return 1.0 / len(candidatos)

    probabilidade = 0.0
    for simbolo in primeiro_dominio & segundo_dominio:
        forcados = sum(1 for dominio in dominios.values() if dominio == {simbolo})
        falta = 2 - forcados
        if falta < 2:
            continue
        nao_forcados = [
            posicao for posicao, dominio in dominios.items()
            if len(dominio) > 1 and simbolo in dominio
        ]
        if len(nao_forcados) < falta:
            continue
        total = math.comb(len(nao_forcados), falta)
        favoraveis = math.comb(len(nao_forcados) - 2, falta - 2)
        probabilidade += favoraveis / total
    return min(probabilidade, 1.0)


def melhor_jogada_por_crenca(estado, bot_id="bot"):
    """Escolhe o par com maior probabilidade de acerto segundo as crenças."""
    inicio_tempo = time.perf_counter()
    dominios = construir_crencas(estado, bot_id=bot_id)
    posicoes_livres = sorted(estado.tabuleiro.posicoes_livres())

    memoria = estado.memoria_bots.get(bot_id, {})
    melhor_par = None
    melhor_probabilidade = 0.0
    melhor_utilidade = -1.0
    melhor_cartas_novas = 0
    pares_certos = 0
    for primeira_posicao, segunda_posicao in itertools.combinations(posicoes_livres, 2):
        probabilidade = probabilidade_par(dominios, primeira_posicao, segunda_posicao)
        if probabilidade >= 1.0:
            pares_certos += 1
        cartas_novas = int(primeira_posicao not in memoria) + int(segunda_posicao not in memoria)
        utilidade = probabilidade + FATOR_INFORMACAO * cartas_novas
        if utilidade > melhor_utilidade:
            melhor_utilidade = utilidade
            melhor_probabilidade = probabilidade
            melhor_cartas_novas = cartas_novas
            melhor_par = (primeira_posicao, segunda_posicao)

    informacao = {
        "algoritmo": "CRENCAS",
        "motivo": "maior_utilidade_com_informacao",
        "jogada": melhor_par,
        "probabilidade_par": round(melhor_probabilidade, 4),
        "ganho_informacao": melhor_cartas_novas,
        "utilidade": round(melhor_utilidade, 4),
        "pares_certos": pares_certos,
        "nos_expandidos": len(posicoes_livres),
        "tempo_ms": round((time.perf_counter() - inicio_tempo) * 1000, 4),
        "memoria_tamanho": len(memoria),
    }
    return melhor_par, informacao
