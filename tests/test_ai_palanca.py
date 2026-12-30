"""
Testes da integracao da IA (parte Palanca).
"""
from agents import AgenteBot
from game import novo_jogo
from ai import escolher_jogada_bot, gerar_tabuleiro_csp, comparar_algoritmos_cenario


def _estado_controlado():
    estado = novo_jogo(n_pares=4)
    posicoes = list(estado.tabuleiro.cartas)
    simbolos = ["A", "B", "C", "D", "A", "B", "C", "D"]
    for posicao, simbolo in zip(posicoes, simbolos):
        estado.tabuleiro.cartas[posicao].simbolo = simbolo
    return estado, posicoes


def test_escolher_jogada_bot_retorna_jogada_valida():
    estado = novo_jogo(n_pares=4, modo="jogador")
    jogada, info = escolher_jogada_bot(estado, bot_id="bot", usar_inferencia=False)
    assert jogada is not None
    pos1, pos2 = jogada
    livres = set(estado.tabuleiro.posicoes_livres())
    assert pos1 in livres and pos2 in livres and pos1 != pos2
    assert info["algoritmo"] in ("A*", "BFS")


def test_escolher_jogada_bot_prefere_par_conhecido():
    estado = novo_jogo(n_pares=4, modo="jogador")
    por = {}
    for pos, carta in estado.tabuleiro.cartas.items():
        por.setdefault(carta.simbolo, []).append(pos)
    simbolo, par = next((s, v) for s, v in por.items() if len(v) == 2)
    estado.memoria_bots["bot"] = {par[0]: simbolo, par[1]: simbolo}
    jogada, info = escolher_jogada_bot(estado, bot_id="bot", usar_inferencia=False)
    assert set(jogada) == set(par)
    assert info["algoritmo"] == "A*"
    assert info["motivo"] == "par_conhecido"


def test_gerar_tabuleiro_csp_wrapper():
    r = gerar_tabuleiro_csp(n_pares=6, dificuldade=2, seed=3)
    assert len(r["posicoes"]) == 12
    assert r["dificuldade"] == 2


def test_comparar_algoritmos_cenario():
    r = comparar_algoritmos_cenario(n_pares=6, memoria_pares=2, seed=1)
    assert "bfs" in r and "astar" in r
    assert r["bfs"]["algoritmo"] == "BFS"
    assert r["astar"]["algoritmo"] == "A*"
    assert r["bfs"]["jogada"] is not None
    assert r["astar"]["jogada"] is not None


def test_agentebot_usa_inferencia_quando_par_conhecido():
    estado, posicoes = _estado_controlado()
    bot = AgenteBot(random_seed=1, bot_id="bot_a")
    for posicao in (posicoes[0], posicoes[4]):
        estado.tabuleiro.revelar(posicao)
        bot.actualizar_conhecimento(estado)
        estado.tabuleiro.esconder(posicao, posicao)

    accao = bot.decidir(estado)
    assert accao == (posicoes[0], posicoes[4])
    assert bot.ultimo_log["algoritmo"] == "INFERENCIA"
    assert "par conhecido" in bot.ultimo_log["justificacao"]
    assert estado.memoria_bots["bot_a"] == bot.memoria


def test_escolher_jogada_astar_usa_crencas():
    from agents.search import escolher_jogada_astar

    estado = novo_jogo(n_pares=4, dificuldade=3)
    posicoes = sorted(estado.tabuleiro.cartas)
    simbolo = estado.tabuleiro.cartas[posicoes[0]].simbolo
    estado.memoria_bots["bot"] = {posicoes[0]: simbolo}
    jogada, info = escolher_jogada_astar(estado, bot_id="bot")
    assert posicoes[0] in jogada
    assert info["motivo"] == "tentativa_completar_par"
    assert info["probabilidade_par"] == round(1 / 3, 4)


def test_agentebot_sem_memoria_usa_pesquisa_palanca():
    estado, posicoes = _estado_controlado()
    bot = AgenteBot(random_seed=7, bot_id="bot_b")
    accao = bot.agir(estado)
    assert accao is not None and len(set(accao)) == 2
    assert set(accao).issubset(set(posicoes))
    assert bot.ultimo_log["algoritmo"] in ("A*", "BFS")
    assert bot.ultimo_log["nivel"] == "INTERMEDIARIO"
    assert estado.memoria_bots["bot_b"] == {}
