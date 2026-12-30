"""Testes do planeamento A* sobre estados e do CSP com MRV."""
from agents.csp import generate_board_csp
from agents.planning import _heuristica_admissivel, planejar_jogada
from game import novo_jogo


def test_heuristica_e_limite_inferior_de_jogadas():
    posicoes = [(linha, coluna) for linha in range(2) for coluna in range(4)]
    assert _heuristica_admissivel(posicoes, {}) == 4
    memoria = {posicoes[0]: "♠", posicoes[5]: "♠"}
    assert _heuristica_admissivel(posicoes, memoria) == 4


def test_planeamento_sem_memoria_devolve_jogada_valida():
    estado = novo_jogo(n_pares=4, dificuldade=3)
    jogada, informacao = planejar_jogada(estado)
    livres = set(estado.tabuleiro.posicoes_livres())
    assert len(set(jogada)) == 2
    assert set(jogada).issubset(livres)
    assert informacao["algoritmo"] == "A*"
    assert informacao["planeamento"] == "estados"
    assert informacao["nos_expandidos"] > 0
    assert informacao["profundidade"] >= 1
    assert informacao["custo_estimado"] > 0


def test_planeamento_joga_par_certo_primeiro():
    estado = novo_jogo(n_pares=4, dificuldade=3)
    posicoes = sorted(estado.tabuleiro.cartas)
    simbolo = estado.tabuleiro.cartas[posicoes[0]].simbolo
    estado.memoria_bots["bot"] = {posicoes[0]: simbolo, posicoes[5]: simbolo}
    jogada, informacao = planejar_jogada(estado)
    assert set(jogada) == {posicoes[0], posicoes[5]}
    assert informacao["motivo"] == "par_conhecido"
    assert informacao["probabilidade_par"] == 1.0


def test_csp_dificuldade_2_usa_mrv_e_forward_checking():
    resultado = generate_board_csp(n_pares=6, dificuldade=2, seed=11)
    assert resultado["algoritmo"] == "CSP-MRV-FC"
    assert resultado["tentativas"] >= 1
