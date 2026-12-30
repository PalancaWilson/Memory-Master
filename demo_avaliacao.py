"""Compara estratégias em várias partidas (Monte Carlo, só consola)."""

import random

from agents.belief import melhor_jogada_por_crenca
from agents.search import escolher_jogada_astar, escolher_jogada_bfs
from game import aplicar_jogada, novo_jogo


def _escolher_aleatorio(estado, gerador_aleatorio):
    return tuple(gerador_aleatorio.sample(estado.tabuleiro.posicoes_livres(), 2))


def _jogar_partida(estrategia, n_pares, dificuldade, semente):
    estado = novo_jogo(n_pares=n_pares, dificuldade=dificuldade, modo="jogador")
    gerador_aleatorio = random.Random(semente)
    memoria = {}
    jogadas = 0
    acertos = 0

    while len(estado.tabuleiro.posicoes_livres()) >= 2:
        if estrategia == "aleatorio":
            jogada = _escolher_aleatorio(estado, gerador_aleatorio)
        elif estrategia == "BFS":
            jogada, _ = escolher_jogada_bfs(estado, bot_id="bot")
        elif estrategia == "A* planeamento":
            jogada, _ = escolher_jogada_astar(estado, bot_id="bot")
        elif estrategia == "crencas":
            jogada, _ = melhor_jogada_por_crenca(estado, bot_id="bot")
        else:
            raise ValueError(f"Estratégia desconhecida: {estrategia}")

        primeira_posicao, segunda_posicao = jogada
        simbolo_um = estado.tabuleiro.cartas[primeira_posicao].simbolo
        simbolo_dois = estado.tabuleiro.cartas[segunda_posicao].simbolo
        estado, resultado = aplicar_jogada(estado, primeira_posicao, segunda_posicao)
        memoria[primeira_posicao] = simbolo_um
        memoria[segunda_posicao] = simbolo_dois
        estado.memoria_bots["bot"] = dict(memoria)
        jogadas += 1
        if resultado == "par":
            acertos += 1

    return jogadas, acertos


def avaliar(partidas=40, n_pares=6, dificuldade=1, semente_base=100):
    """Devolve médias de jogadas e acertos por estratégia."""
    resultados = {}
    for indice, estrategia in enumerate(("aleatorio", "BFS", "A* planeamento", "crencas")):
        total_jogadas = 0
        total_acertos = 0
        for numero in range(partidas):
            jogadas, acertos = _jogar_partida(
                estrategia, n_pares, dificuldade, semente_base + indice * 1000 + numero
            )
            total_jogadas += jogadas
            total_acertos += acertos
        resultados[estrategia] = {
            "jogadas_medias": round(total_jogadas / partidas, 2),
            "acertos_medios": round(total_acertos / partidas, 2),
            "taxa_acerto": round(total_acertos / total_jogadas, 3),
        }
    return resultados


if __name__ == "__main__":
    print("Comparação Monte Carlo (6 pares, dificuldade 1, 40 partidas):")
    for nome, metricas in avaliar().items():
        print(
            f"{nome:15} | jogadas: {metricas['jogadas_medias']:6.2f} "
            f"| acertos: {metricas['acertos_medios']:5.2f} "
            f"| taxa: {metricas['taxa_acerto']:.3f}"
        )
