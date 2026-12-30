"""Testes das crenças e propagação de restrições (parte Palanca)."""
from game import novo_jogo
from agents.belief import construir_crencas, probabilidade_par, melhor_jogada_por_crenca


def _tabuleiro_controlado(n_pares, dificuldade=1, simbolos=None):
    estado = novo_jogo(n_pares=n_pares, dificuldade=dificuldade)
    posicoes = sorted(estado.tabuleiro.cartas)
    if simbolos is None:
        simbolos = [chr(0x2660 + indice) for indice in range(n_pares)] * 2
    for posicao, simbolo in zip(posicoes, simbolos):
        estado.tabuleiro.cartas[posicao].simbolo = simbolo
    return estado, posicoes


def test_crencas_respeitam_contagem_de_cada_simbolo():
    estado, posicoes = _tabuleiro_controlado(3)
    estado.memoria_bots["bot"] = {posicoes[0]: "♠", posicoes[3]: "♠"}
    dominios = construir_crencas(estado)
    assert dominios[posicoes[0]] == {"♠"}
    assert "♠" not in dominios[posicoes[1]]
    assert "♠" not in dominios[posicoes[5]]


def test_probabilidade_par_com_uma_carta_conhecida():
    estado, posicoes = _tabuleiro_controlado(3)
    estado.memoria_bots["bot"] = {posicoes[0]: "♠"}
    dominios = construir_crencas(estado)
    assert probabilidade_par(dominios, posicoes[0], posicoes[3]) == 1 / 5
    assert probabilidade_par(dominios, posicoes[0], posicoes[1]) == 1 / 5


def test_dificuldade_3_propaga_conflito_de_linha_e_coluna():
    simbolos = ["♠", "♡", "♢", "♣", "♡", "♠", "♣", "♢"]
    estado, posicoes = _tabuleiro_controlado(4, dificuldade=3, simbolos=simbolos)
    estado.memoria_bots["bot"] = {posicoes[0]: "♠"}
    dominios = construir_crencas(estado)
    for outra_posicao in posicoes[1:]:
        if outra_posicao[0] == posicoes[0][0] or outra_posicao[1] == posicoes[0][1]:
            assert "♠" not in dominios[outra_posicao]
    assert probabilidade_par(dominios, posicoes[0], posicoes[5]) == 1 / 3


def test_crencas_nao_espreitam_cartas_ocultas():
    estado_um, posicoes = _tabuleiro_controlado(3, dificuldade=2)
    estado_dois, _ = _tabuleiro_controlado(
        3, dificuldade=2, simbolos=["♢", "♠", "♡", "♢", "♠", "♡"]
    )
    for estado in (estado_um, estado_dois):
        estado.memoria_bots["bot"] = {posicoes[0]: "♠"}
    assert construir_crencas(estado_um) == construir_crencas(estado_dois)


def test_melhor_jogada_por_crenca_deduz_par_pela_restricao():
    simbolos = ["♠", "♡", "♢", "♣", "♡", "♠", "♣", "♢"]
    estado, posicoes = _tabuleiro_controlado(4, dificuldade=3, simbolos=simbolos)
    estado.memoria_bots["bot"] = {posicoes[0]: "♠"}
    jogada, informacao = melhor_jogada_por_crenca(estado)
    assert set(jogada) == {posicoes[0], posicoes[5]}
    assert informacao["probabilidade_par"] == round(1 / 3, 4)
    assert informacao["algoritmo"] == "CRENCAS"
