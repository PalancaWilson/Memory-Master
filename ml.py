"""Classificação de nível de jogador e adaptação do Memory Master.

Os dados iniciais são sintéticos e servem para demonstração, não como evidência
clínica ou de desempenho real. O artefacto joblib/pickle só deve ser carregado
quando tiver sido produzido localmente ou vier de uma fonte de confiança.
"""

import csv
import math
import os
from pathlib import Path
import random
import tempfile
from typing import Iterable, Mapping, Any

import joblib
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

FEATURE_NAMES = (
    "taxa_acerto",
    "tentativas",
    "pares_encontrados",
    "erros_consecutivos",
    "tempo_resposta_medio",
)
LEVELS = ("INICIANTE", "INTERMEDIARIO", "AVANCADO")
MODEL_PATH = Path(__file__).resolve().parent / "models" / "player_level.pkl"
DATASET_PATH = Path(__file__).resolve().parent / "data" / "player_sessions.csv"
_ARTIFACT_VERSION = 1
_MAX_MODEL_BYTES = 25 * 1024 * 1024


def _validar_features(features: Mapping[str, Any]) -> dict[str, float]:
    if not isinstance(features, Mapping):
        raise ValueError("features deve ser um mapeamento de métricas.")
    normalizadas: dict[str, float] = {}
    for nome in FEATURE_NAMES:
        valor = features.get(nome)
        if isinstance(valor, bool) or not isinstance(valor, (int, float)):
            raise ValueError(f"Feature '{nome}' em falta ou não numérica.")
        valor = float(valor)
        if not math.isfinite(valor) or valor < 0:
            raise ValueError(f"Feature '{nome}' deve ser finita e não negativa.")
        normalizadas[nome] = valor

    if normalizadas["taxa_acerto"] > 1:
        raise ValueError("taxa_acerto deve estar entre 0 e 1.")
    if normalizadas["tentativas"] < 1:
        raise ValueError("tentativas deve ser pelo menos 1.")
    if normalizadas["pares_encontrados"] > normalizadas["tentativas"]:
        raise ValueError("pares_encontrados não pode exceder tentativas.")
    if normalizadas["erros_consecutivos"] > normalizadas["tentativas"]:
        raise ValueError("erros_consecutivos não pode exceder tentativas.")
    return normalizadas


def gerar_dados_sinteticos(n_amostras: int = 300, random_state: int = 42) -> tuple[list[dict[str, float]], list[str]]:
    """Cria sessões simuladas, distribuídas pelas três classes documentadas."""
    if not isinstance(n_amostras, int) or n_amostras < 15:
        raise ValueError("n_amostras deve ser um inteiro >= 15 para a divisão estratificada.")

    rng = random.Random(random_state)
    rotulos = [LEVELS[i % len(LEVELS)] for i in range(n_amostras)]
    rng.shuffle(rotulos)
    features: list[dict[str, float]] = []
    for nivel in rotulos:
        # Uma sessão termina no máximo com os dez pares do nível mais difícil.
        tentativas = rng.randint(5, 18)
        if nivel == "INICIANTE":
            taxa_base = rng.uniform(0.08, 0.36)
            tempo = rng.uniform(4.5, 12.0)
            erros = rng.randint(2, min(9, tentativas))
        elif nivel == "INTERMEDIARIO":
            taxa_base = rng.uniform(0.30, 0.62)
            tempo = rng.uniform(2.0, 6.0)
            erros = rng.randint(0, min(5, tentativas))
        else:
            taxa_base = rng.uniform(0.55, 0.92)
            tempo = rng.uniform(0.5, 3.5)
            erros = rng.randint(0, min(2, tentativas))

        pares = min(10, tentativas, round(taxa_base * tentativas))
        features.append({
            # Mantém as métricas coerentes com a recolha actual de main.py:
            # taxa_acerto = pares_encontrados / tentativas.
            "taxa_acerto": round(pares / tentativas, 4),
            "tentativas": float(tentativas),
            "pares_encontrados": float(pares),
            "erros_consecutivos": float(erros),
            "tempo_resposta_medio": round(tempo, 3),
        })
    return features, rotulos


def _guardar_modelo(modelo: DecisionTreeClassifier, destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    artefacto = {
        "version": _ARTIFACT_VERSION,
        "feature_names": FEATURE_NAMES,
        "model": modelo,
    }
    temporario = None
    try:
        with tempfile.NamedTemporaryFile(dir=destino.parent, suffix=".tmp", delete=False) as ficheiro:
            temporario = Path(ficheiro.name)
        joblib.dump(artefacto, temporario)
        os.chmod(temporario, 0o600)
        os.replace(temporario, destino)
    finally:
        if temporario is not None and temporario.exists():
            temporario.unlink()


def treinar_modelo(
    dados: Iterable[tuple[Mapping[str, Any], str]] | None = None,
    *,
    model_path: str | Path = MODEL_PATH,
    random_state: int = 42,
) -> dict[str, Any]:
    """Treina e persiste uma árvore; devolve modelo, métricas e dimensão dos dados."""
    if dados is None:
        amostras, rotulos = gerar_dados_sinteticos(random_state=random_state)
    else:
        registos = list(dados)
        amostras = []
        rotulos = []
        for features, rotulo in registos:
            if rotulo not in LEVELS:
                raise ValueError(f"Rótulo desconhecido: {rotulo!r}.")
            amostras.append(_validar_features(features))
            rotulos.append(rotulo)
        if len(amostras) < 15:
            raise ValueError("São necessárias pelo menos 15 sessões para treinar.")

    contagens = {nivel: rotulos.count(nivel) for nivel in LEVELS}
    if any(contagens[nivel] < 2 for nivel in LEVELS):
        raise ValueError("O treino requer pelo menos duas amostras de cada nível.")

    matriz = [[amostra[nome] for nome in FEATURE_NAMES] for amostra in amostras]
    x_treino, x_teste, y_treino, y_teste = train_test_split(
        matriz,
        rotulos,
        test_size=0.25,
        random_state=random_state,
        stratify=rotulos,
    )
    modelo = DecisionTreeClassifier(max_depth=5, min_samples_leaf=2, random_state=random_state)
    modelo.fit(x_treino, y_treino)
    previsoes = modelo.predict(x_teste)
    metricas = {
        "accuracy": float(accuracy_score(y_teste, previsoes)),
        "classification_report": classification_report(
            y_teste, previsoes, labels=list(LEVELS), output_dict=True, zero_division=0
        ),
        "n_treino": len(x_treino),
        "n_teste": len(x_teste),
    }
    _guardar_modelo(modelo, Path(model_path))
    return {"model": modelo, "metrics": metricas, "n_amostras": len(amostras)}


def carregar_modelo(
    model_path: str | Path = MODEL_PATH,
    *,
    treinar_se_inexistente: bool = True,
) -> DecisionTreeClassifier:
    """Carrega apenas artefacto regular, pequeno e com esquema esperado.

    joblib/pickle pode executar código durante a desserialização. Por isso, esta
    função só deve receber o caminho do modelo local treinado por este módulo;
    nunca carregue artefactos recebidos de utilizadores ou fontes não confiáveis.
    """
    caminho = Path(model_path)
    if not caminho.exists():
        if not treinar_se_inexistente:
            raise FileNotFoundError(f"Modelo não encontrado: {caminho}")
        treinar_modelo(model_path=caminho)
    if caminho.is_symlink() or not caminho.is_file():
        raise ValueError("O caminho do modelo deve apontar para um ficheiro regular, não symlink.")
    if caminho.stat().st_size > _MAX_MODEL_BYTES:
        raise ValueError("O ficheiro do modelo excede o limite de tamanho permitido.")

    # A desserialização é inerentemente insegura para ficheiros não confiáveis.
    try:
        artefacto = joblib.load(caminho)
    except Exception as erro:
        raise ValueError("Artefacto do modelo inválido ou corrompido.") from erro
    if not isinstance(artefacto, dict):
        raise ValueError("Formato de artefacto inválido.")
    if artefacto.get("version") != _ARTIFACT_VERSION or artefacto.get("feature_names") != FEATURE_NAMES:
        raise ValueError("Versão ou esquema do modelo incompatível.")
    modelo = artefacto.get("model")
    if not isinstance(modelo, DecisionTreeClassifier):
        raise ValueError("O artefacto não contém um DecisionTreeClassifier.")
    if not set(modelo.classes_).issubset(set(LEVELS)):
        raise ValueError("O modelo contém classes não reconhecidas.")
    return modelo


def predict_player_level(
    features: Mapping[str, Any],
    *,
    model: DecisionTreeClassifier | None = None,
    model_path: str | Path = MODEL_PATH,
    treinar_se_inexistente: bool = True,
) -> str:
    """Classifica uma sessão como INICIANTE, INTERMEDIARIO ou AVANCADO."""
    validas = _validar_features(features)
    classificador = model or carregar_modelo(
        model_path,
        treinar_se_inexistente=treinar_se_inexistente,
    )
    vector = [[validas[nome] for nome in FEATURE_NAMES]]
    return str(classificador.predict(vector)[0])


def criar_bot_adaptativo(
    features: Mapping[str, Any],
    *,
    model: DecisionTreeClassifier | None = None,
    model_path: str | Path = MODEL_PATH,
    nome: str = "Bot adaptativo",
    random_seed: int | None = None,
    bot_id: str = "bot",
):
    """Classifica a sessão e cria um bot configurado com a política prevista."""
    from agents import AgenteBot

    nivel = predict_player_level(features, model=model, model_path=model_path)
    return AgenteBot(nome=nome, nivel=nivel, random_seed=random_seed, bot_id=bot_id), nivel


def actualizar_conjunto_dados(
    features: Mapping[str, Any],
    nivel: str,
    *,
    dataset_path: str | Path = DATASET_PATH,
) -> Path:
    """Acrescenta uma sessão real validada ao CSV, sem re-treino automático."""
    validas = _validar_features(features)
    if nivel not in LEVELS:
        raise ValueError(f"Nível desconhecido: {nivel!r}.")
    caminho = Path(dataset_path)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    novo = not caminho.exists() or caminho.stat().st_size == 0
    with caminho.open("a", newline="", encoding="utf-8") as ficheiro:
        escritor = csv.DictWriter(ficheiro, fieldnames=[*FEATURE_NAMES, "nivel"])
        if novo:
            escritor.writeheader()
        escritor.writerow({**validas, "nivel": nivel})
    return caminho


def retreinar_com_sessoes_reais(
    *,
    dataset_path: str | Path = DATASET_PATH,
    model_path: str | Path = MODEL_PATH,
    random_state: int = 42,
) -> dict[str, Any]:
    """Re-treina explicitamente com o CSV de sessões reais validado."""
    caminho = Path(dataset_path)
    if not caminho.is_file():
        raise FileNotFoundError(f"Conjunto de sessões não encontrado: {caminho}")
    dados: list[tuple[dict[str, str], str]] = []
    with caminho.open(newline="", encoding="utf-8") as ficheiro:
        leitor = csv.DictReader(ficheiro)
        campos_esperados = {*FEATURE_NAMES, "nivel"}
        if not campos_esperados.issubset(set(leitor.fieldnames or [])):
            raise ValueError("O CSV não contém todas as colunas obrigatórias.")
        for linha in leitor:
            nivel = linha.pop("nivel", None)
            try:
                features = {nome: float(linha[nome]) for nome in FEATURE_NAMES}
            except (TypeError, ValueError, KeyError) as erro:
                raise ValueError("O CSV contém uma sessão incompleta ou inválida.") from erro
            dados.append((features, nivel))
    return treinar_modelo(dados, model_path=model_path, random_state=random_state)


# Nome alternativo para uso em código que prefira a forma nominal do objectivo.
generate_synthetic_data = gerar_dados_sinteticos
train_model = treinar_modelo
load_model = carregar_modelo
update_dataset = actualizar_conjunto_dados
retrain_with_real_sessions = retreinar_com_sessoes_reais
