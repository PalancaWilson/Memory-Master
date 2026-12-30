"""Inferência: usar a memória para encontrar um par certo (forward chaining)."""

import time


def _construir_factos(estado, bot_id="bot"):
    """Factos = cartas que o bot viu e que ainda estão livres."""
    memoria = estado.memoria_bots.get(bot_id, {})
    posicoes_livres = set(estado.tabuleiro.posicoes_livres())
    factos = [
        ("carta", posicao, simbolo)
        for posicao, simbolo in memoria.items()
        if posicao in posicoes_livres
    ]
    return factos, posicoes_livres


def _forward_chaining(factos):
    """Aplica duas regras simples sobre os factos."""
    por_simbolo = {}
    for _, posicao, simbolo in factos:
        por_simbolo.setdefault(simbolo, []).append(posicao)

    conclusoes = []
    for simbolo, posicoes in por_simbolo.items():
        if len(posicoes) >= 2:
            # R1: duas posições com o mesmo símbolo = par certo
            conclusoes.append({
                "tipo": "par_certo", "pos1": posicoes[0], "pos2": posicoes[1],
                "simbolo": simbolo, "regra": "R1_par_certo",
            })
        else:
            # R2: símbolo visto uma vez = ainda sem par
            conclusoes.append({
                "tipo": "pendente", "pos1": posicoes[0], "pos2": None,
                "simbolo": simbolo, "regra": "R2_pendente",
            })

    base = {
        "pares_inferidos": [conclusao for conclusao in conclusoes if conclusao["tipo"] == "par_certo"],
        "pendentes": [conclusao for conclusao in conclusoes if conclusao["tipo"] == "pendente"],
    }
    return conclusoes, base


def inferir_jogada(estado, bot_id="bot"):
    """Devolve o par deduzido da memória, ou None se não houver."""
    inicio_tempo = time.perf_counter()
    factos, posicoes_livres = _construir_factos(estado, bot_id)
    _, base = _forward_chaining(factos)

    jogada, simbolo, regra = None, None, None
    for conclusao in base["pares_inferidos"]:
        if conclusao["pos1"] in posicoes_livres and conclusao["pos2"] in posicoes_livres:
            jogada = (conclusao["pos1"], conclusao["pos2"])
            simbolo = conclusao["simbolo"]
            regra = conclusao["regra"]
            break

    informacao = {
        "algoritmo": "INFERENCIA",
        "motivo": "par_inferido_por_regra" if jogada else "sem_par_certo",
        "jogada": jogada,
        "regra": regra,
        "simbolo_inferido": simbolo,
        "factos": len(factos),
        "pares_inferidos": len(base["pares_inferidos"]),
        "pendentes": len(base["pendentes"]),
        "nos_expandidos": len(factos),
        "tempo_ms": round((time.perf_counter() - inicio_tempo) * 1000, 4),
        "memoria_tamanho": len(estado.memoria_bots.get(bot_id, {})),
    }
    return jogada, informacao
