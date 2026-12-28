import csv

import pytest
from sklearn.tree import DecisionTreeClassifier

from ml import (
    LEVELS,
    actualizar_conjunto_dados,
    carregar_modelo,
    criar_bot_adaptativo,
    gerar_dados_sinteticos,
    predict_player_level,
    retreinar_com_sessoes_reais,
    treinar_modelo,
)


PERFIL_INICIANTE = {
    "taxa_acerto": 0.15,
    "tentativas": 20,
    "pares_encontrados": 3,
    "erros_consecutivos": 6,
    "tempo_resposta_medio": 8.0,
}
PERFIL_AVANCADO = {
    "taxa_acerto": 0.85,
    "tentativas": 15,
    "pares_encontrados": 13,
    "erros_consecutivos": 0,
    "tempo_resposta_medio": 1.2,
}


def test_dados_sinteticos_tem_300_amostras_e_tres_classes():
    features, rotulos = gerar_dados_sinteticos()
    assert len(features) == len(rotulos) == 300
    assert set(rotulos) == set(LEVELS)
    assert all(set(amostra) == {
        "taxa_acerto", "tentativas", "pares_encontrados",
        "erros_consecutivos", "tempo_resposta_medio",
    } for amostra in features)


def test_treino_carregamento_e_classificacao(tmp_path):
    model_path = tmp_path / "models" / "player_level.pkl"
    resultado = treinar_modelo(model_path=model_path)
    modelo = carregar_modelo(model_path, treinar_se_inexistente=False)

    assert isinstance(modelo, DecisionTreeClassifier)
    assert model_path.is_file()
    assert 0 <= resultado["metrics"]["accuracy"] <= 1
    assert resultado["metrics"]["n_treino"] + resultado["metrics"]["n_teste"] == 300
    assert predict_player_level(PERFIL_INICIANTE, model=modelo) == "INICIANTE"
    assert predict_player_level(PERFIL_AVANCADO, model=modelo) == "AVANCADO"


def test_carregamento_treina_se_modelo_ausente(tmp_path):
    model_path = tmp_path / "novo.pkl"
    modelo = carregar_modelo(model_path)
    assert isinstance(modelo, DecisionTreeClassifier)
    assert model_path.is_file()


def test_carregamento_sem_treino_falha_se_modelo_ausente(tmp_path):
    with pytest.raises(FileNotFoundError):
        carregar_modelo(tmp_path / "ausente.pkl", treinar_se_inexistente=False)


def test_classificacao_configura_politica_do_bot(tmp_path):
    model_path = tmp_path / "player_level.pkl"
    treinar_modelo(model_path=model_path)
    bot, nivel = criar_bot_adaptativo(PERFIL_AVANCADO, model_path=model_path)
    assert nivel == "AVANCADO"
    assert bot.nivel == nivel
    assert bot.limite_memoria is None
    assert bot.exploracao == 0.10


def test_carregamento_rejeita_artefacto_corrompido(tmp_path):
    model_path = tmp_path / "corrompido.pkl"
    model_path.write_bytes(b"nao e um modelo")
    with pytest.raises(ValueError, match="inválido ou corrompido"):
        carregar_modelo(model_path)


def test_features_invalidas_ou_incompletas_sao_rejeitadas():
    with pytest.raises(ValueError, match="em falta"):
        predict_player_level({"taxa_acerto": 0.5}, model=DecisionTreeClassifier())
    invalidas = {**PERFIL_INICIANTE, "taxa_acerto": 1.2}
    with pytest.raises(ValueError, match="entre 0 e 1"):
        predict_player_level(invalidas, model=DecisionTreeClassifier())
    with pytest.raises(ValueError, match="não pode exceder"):
        predict_player_level({**PERFIL_INICIANTE, "pares_encontrados": 25}, model=DecisionTreeClassifier())


def test_actualizacao_e_retreino_controlado_com_sessoes_reais(tmp_path):
    dataset = tmp_path / "dados" / "sessoes.csv"
    modelo = tmp_path / "modelo.pkl"
    sinteticas, niveis = gerar_dados_sinteticos(30)
    for features, nivel in zip(sinteticas, niveis):
        actualizar_conjunto_dados(features, nivel, dataset_path=dataset)

    with dataset.open(newline="", encoding="utf-8") as ficheiro:
        assert len(list(csv.DictReader(ficheiro))) == 30
    resultado = retreinar_com_sessoes_reais(dataset_path=dataset, model_path=modelo)
    assert resultado["n_amostras"] == 30
    assert modelo.is_file()


def test_retreino_rejeita_csv_incompleto(tmp_path):
    dataset = tmp_path / "incompleto.csv"
    dataset.write_text("taxa_acerto,nivel\n0.5,INICIANTE\n", encoding="utf-8")
    with pytest.raises(ValueError, match="colunas obrigatórias"):
        retreinar_com_sessoes_reais(dataset_path=dataset, model_path=tmp_path / "modelo.pkl")


def test_treino_rejeita_rotulos_invalidos(tmp_path):
    with pytest.raises(ValueError, match="Rótulo desconhecido"):
        treinar_modelo([(PERFIL_INICIANTE, "DESCONHECIDO")], model_path=tmp_path / "modelo.pkl")
