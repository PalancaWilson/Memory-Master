"""Testes da cadeia completa: AgenteBot + IA Palanca + regras + ML."""
from agents import AgenteBot
from game import aplicar_jogada, novo_jogo
from ml import criar_bot_adaptativo, predict_player_level


def test_ciclo_completo_bot_sem_espreitar_ocultas():
    estado = novo_jogo(n_pares=4, modo="jogador")
    bot = AgenteBot(nome="Bot", nivel="INTERMEDIARIO", bot_id="bot")
    turnos = 0
    while not estado.tabuleiro.fim_de_jogo() and turnos < 40:
        accao = bot.decidir(estado)
        assert accao is not None
        pos1, pos2 = accao
        simbolo1 = estado.tabuleiro.cartas[pos1].simbolo
        simbolo2 = estado.tabuleiro.cartas[pos2].simbolo
        estado.tabuleiro.revelar(pos1)
        estado.tabuleiro.revelar(pos2)
        _, resultado = aplicar_jogada(estado, pos1, pos2)
        bot.actualizar_memoria(estado, {
            pos1: (simbolo1, resultado == "par"),
            pos2: (simbolo2, resultado == "par"),
        })
        bot.registar_resultado(accao, resultado)
        estado.memoria_bots["bot"] = dict(bot.memoria)
        assert estado.memoria_bots["bot"] == bot.memoria
        turnos += 1
    assert estado.tabuleiro.fim_de_jogo()
    assert bot.logs_decisao


def test_ml_classifica_e_adapta_bot():
    features = {
        "taxa_acerto": 0.8,
        "tentativas": 10,
        "pares_encontrados": 8,
        "erros_consecutivos": 0,
        "tempo_resposta_medio": 1.5,
    }
    nivel = predict_player_level(features)
    assert nivel in ("INICIANTE", "INTERMEDIARIO", "AVANCADO")
    bot_adaptativo, nivel_bot = criar_bot_adaptativo(features, bot_id="bot")
    assert isinstance(bot_adaptativo, AgenteBot)
    assert nivel_bot == nivel
    assert bot_adaptativo.nivel == nivel


def test_log_de_decisoes_regista_probabilidade(tmp_path):
    import ai

    caminho = tmp_path / "decisions_log.csv"
    estado = novo_jogo(n_pares=4, dificuldade=3)
    jogada, info = ai.escolher_jogada_bot(estado, bot_id="bot", usar_inferencia=False)
    assert jogada is not None
    ai.registar_decisao_log(info, caminho=str(caminho), estado=estado, bot_id="bot")
    conteudo = caminho.read_text(encoding="utf-8")
    assert "probabilidade_par" in conteudo
