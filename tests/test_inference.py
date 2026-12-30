"""
Testes do agente logico (inferência / forward chaining).
Responsavel: Palanca
"""
from game import novo_jogo
from agents.inference import inferir_jogada, _construir_factos, _forward_chaining


def test_inferencia_detecta_par_certo():
    estado = novo_jogo(n_pares=4, modo="jogador")
    por = {}
    for pos, carta in estado.tabuleiro.cartas.items():
        por.setdefault(carta.simbolo, []).append(pos)
    simbolo, par = next((s, v) for s, v in por.items() if len(v) == 2)
    estado.memoria_bots["bot"] = {par[0]: simbolo, par[1]: simbolo}

    jogada, info = inferir_jogada(estado, bot_id="bot")
    assert jogada is not None
    assert set(jogada) == set(par)
    assert info["algoritmo"] == "INFERENCIA"
    assert info["motivo"] == "par_inferido_por_regra"
    assert info["regra"] == "R1_par_certo"


def test_inferencia_sem_par_retorna_none():
    estado = novo_jogo(n_pares=4, modo="jogador")
    livres = estado.tabuleiro.posicoes_livres()
    # memoria com cartas de simbolos diferentes (sem par)
    vistos = {}
    memoria = {}
    for pos in livres:
        s = estado.tabuleiro.cartas[pos].simbolo
        if s not in vistos:
            memoria[pos] = s
            vistos[s] = pos
        if len(memoria) >= 3:
            break
    # garante que nao formou par
    por = {}
    for p, s in memoria.items():
        por.setdefault(s, []).append(p)
    assert all(len(v) == 1 for v in por.values())

    estado.memoria_bots["bot"] = memoria
    jogada, info = inferir_jogada(estado, bot_id="bot")
    assert jogada is None
    assert info["motivo"] == "sem_par_certo"
    assert info["pares_inferidos"] == 0


def test_forward_chaining_gera_pendentes():
    estado = novo_jogo(n_pares=4, modo="jogador")
    livres = estado.tabuleiro.posicoes_livres()
    # um simbolo isolado conhecido
    pos = livres[0]
    simbolo = estado.tabuleiro.cartas[pos].simbolo
    estado.memoria_bots["bot"] = {pos: simbolo}
    factos, _ = _construir_factos(estado, bot_id="bot")
    conclusoes, base = _forward_chaining(factos)
    assert len(conclusoes) == 1
    assert conclusoes[0]["tipo"] == "pendente"
    assert base["pares_inferidos"] == []
