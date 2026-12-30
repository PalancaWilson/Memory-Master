"""Demo simples no terminal: BFS e A*. Executar: python demo_search.py"""
from game import novo_jogo
from agents.search import bfs_ordem_exploracao, escolher_jogada_bfs, astar_ranking, escolher_jogada_astar


def _par_de_um_simbolo(estado):
    por_simbolo = {}
    for posicao, carta in estado.tabuleiro.cartas.items():
        por_simbolo.setdefault(carta.simbolo, []).append(posicao)
    return next(
        (simbolo, posicoes) for simbolo, posicoes in por_simbolo.items() if len(posicoes) == 2
    )


def main():
    print("=== 1) BFS sem memória ===")
    estado = novo_jogo(n_pares=4)
    ordem, metricas = bfs_ordem_exploracao(estado.tabuleiro, {})
    jogada, informacao = escolher_jogada_bfs(estado, "bot")
    print("ordem:", ordem)
    print("jogada:", jogada, "| motivo:", informacao["motivo"], "| ns:", metricas["nos_expandidos"])

    print("\n=== 2) A* com par conhecido ===")
    estado = novo_jogo(n_pares=4)
    simbolo, par = _par_de_um_simbolo(estado)
    estado.memoria_bots["bot"] = {par[0]: simbolo, par[1]: simbolo}
    jogada, informacao = escolher_jogada_astar(estado, "bot")
    print("memória:", estado.memoria_bots["bot"])
    print("jogada:", jogada, "| motivo:", informacao["motivo"])

    print("\n=== 3) A* sem memória ===")
    estado = novo_jogo(n_pares=4)
    ranking, _ = astar_ranking(estado.tabuleiro, {})
    jogada, informacao = escolher_jogada_astar(estado, "bot")
    print("top 4:", [(entrada["pos"], entrada["f"]) for entrada in ranking[:4]])
    print("jogada:", jogada, "| motivo:", informacao["motivo"])


if __name__ == "__main__":
    main()
