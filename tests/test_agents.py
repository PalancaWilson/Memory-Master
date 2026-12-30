from agents import AgenteBot, AgenteHumano
from game import novo_jogo


def _estado_controlado():
    estado = novo_jogo(n_pares=4)
    posicoes = list(estado.tabuleiro.cartas)
    simbolos = ["A", "B", "C", "D", "A", "B", "C", "D"]
    for posicao, simbolo in zip(posicoes, simbolos):
        estado.tabuleiro.cartas[posicao].simbolo = simbolo
    return estado, posicoes


def test_bot_so_memoriza_cartas_observadas():
    estado, posicoes = _estado_controlado()
    bot = AgenteBot(random_seed=1)
    bot.agir(estado)
    assert bot.memoria == {}

    estado.tabuleiro.revelar(posicoes[0])
    bot.actualizar_conhecimento(estado)
    assert bot.memoria == {posicoes[0]: "A"}
    assert posicoes[1] not in bot.memoria


def test_bot_regista_revelacoes_e_pares_confirmados():
    estado, posicoes = _estado_controlado()
    bot = AgenteBot(random_seed=1)
    for posicao in (posicoes[0], posicoes[4]):
        estado.tabuleiro.revelar(posicao)
        bot.actualizar_conhecimento(estado)
        estado.tabuleiro.esconder(posicao, posicao)

    assert bot.memoria[posicoes[0]] == bot.memoria[posicoes[4]] == "A"
    assert bot.decidir(estado) == (posicoes[0], posicoes[4])
    assert "par conhecido" in bot.ultimo_log["justificacao"]


def test_bot_regista_resultado_e_historico():
    estado, posicoes = _estado_controlado()
    bot = AgenteBot()
    bot.registar_resultado((posicoes[0], posicoes[4]), "par")
    assert frozenset((posicoes[0], posicoes[4])) in bot.pares_confirmados
    assert bot.historico_tentativas[-1]["resultado"] == "par"


def test_bot_confirma_par_visivel_no_estado_real():
    estado, posicoes = _estado_controlado()
    bot = AgenteBot()
    estado.tabuleiro.revelar(posicoes[0])
    estado.tabuleiro.revelar(posicoes[4])
    assert estado.tabuleiro.verificar_par(posicoes[0], posicoes[4])

    bot.actualizar_conhecimento(estado)
    assert frozenset((posicoes[0], posicoes[4])) in bot.pares_confirmados


def test_bot_escolhe_duas_cartas_livres_quando_memoria_vazia():
    estado, posicoes = _estado_controlado()
    bot = AgenteBot(random_seed=7)
    accao = bot.agir(estado)
    assert accao is not None and len(set(accao)) == 2
    assert set(accao).issubset(set(posicoes))
    assert bot.ultimo_log["nivel"] == "INTERMEDIARIO"


def test_niveis_alteram_capacidade_e_exploracao():
    estado, posicoes = _estado_controlado()
    iniciante = AgenteBot(nivel="INICIANTE")
    avancado = AgenteBot(nivel="AVANCADO")
    for posicao in posicoes:
        estado.tabuleiro.revelar(posicao)
        iniciante.actualizar_conhecimento(estado)
        avancado.actualizar_conhecimento(estado)
        estado.tabuleiro.esconder(posicao, posicao)

    assert len(iniciante.memoria) == 4
    assert len(avancado.memoria) == 8
    assert iniciante.exploracao > avancado.exploracao


def test_agente_humano_valida_accao_fornecida():
    estado, posicoes = _estado_controlado()
    humano = AgenteHumano()
    assert humano.decidir(estado) is None
    assert humano.agir(estado, (posicoes[0], posicoes[1])) == (posicoes[0], posicoes[1])


def test_agente_humano_rejeita_posicao_invalida():
    estado, posicoes = _estado_controlado()
    humano = AgenteHumano()
    try:
        humano.decidir(estado, (posicoes[0], (99, 99)))
    except ValueError as erro:
        assert "indisponível" in str(erro)
    else:
        raise AssertionError("Era esperada a rejeição da posição inválida.")


def test_agente_rejeita_estado_incompleto():
    bot = AgenteBot()
    try:
        bot.agir(object())
    except ValueError as erro:
        assert "tabuleiro.cartas" in str(erro)
    else:
        raise AssertionError("Era esperada a validação do estado.")
