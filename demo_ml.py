"""Demonstração terminal da classificação e da estratégia adaptativa do bot."""

from typing import Any

from agents import AgenteBot
from game import novo_jogo
from ml import MODEL_PATH, criar_bot_adaptativo


PERFIS: dict[str, dict[str, float]] = {
    "perfil com desempenho baixo": {
        "taxa_acerto": 0.15,
        "tentativas": 20,
        "pares_encontrados": 3,
        "erros_consecutivos": 6,
        "tempo_resposta_medio": 8.0,
    },
    "perfil com desempenho alto": {
        "taxa_acerto": 0.75,
        "tentativas": 12,
        "pares_encontrados": 9,
        "erros_consecutivos": 0,
        "tempo_resposta_medio": 1.2,
    },
}


def _alimentar_memoria_com_revelacoes(agente: AgenteBot, estado: Any, limite: int = 8) -> None:
    """Simula observações válidas: cada carta é revelada antes de ser escondida."""
    for posicao in list(estado.tabuleiro.cartas)[:limite]:
        estado.tabuleiro.revelar(posicao)
        agente.actualizar_conhecimento(estado)
        estado.tabuleiro.esconder(posicao, posicao)


def executar_demo(model_path=MODEL_PATH) -> None:
    estado = novo_jogo(n_pares=4)
    for indice, (nome, features) in enumerate(PERFIS.items()):
        bot, nivel = criar_bot_adaptativo(
            features,
            model_path=model_path,
            nome=f"Bot {nome}",
            random_seed=indice,
        )
        _alimentar_memoria_com_revelacoes(bot, estado)
        accao = bot.agir(estado)

        print(f"\n=== {nome} ===")
        print(f"Métricas: {features}")
        print(f"Nível previsto: {nivel}")
        print(
            "Política aplicada: "
            f"limite de memória={bot.limite_memoria if bot.limite_memoria is not None else 'ilimitado'}, "
            f"exploração={bot.exploracao:.0%}, cartas lembradas={len(bot.memoria)}"
        )
        if accao is None:
            print("Sem jogada legal disponível.")
        else:
            log = bot.ultimo_log or {}
            print(f"Decisão: {accao}; justificação: {log.get('justificacao', 'sem registo')}")


if __name__ == "__main__":
    executar_demo()
