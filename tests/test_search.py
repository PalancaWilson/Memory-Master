import pytest
from game import novo_jogo, aplicar_jogada
from agents.search import (
    bfs_ordem_exploracao,
    escolher_jogada_bfs,
    astar_ranking,
    escolher_jogada_astar,
)


def test_bfs_retorna_ordem_valida():
    estado = novo_jogo(n_pares=4, modo="jogador")
    ordem, metricas = bfs_ordem_exploracao(estado.tabuleiro, {})
    livres = set(estado.tabuleiro.posicoes_livres())
    assert len(ordem) == len(livres)
    assert set(ordem) == livres
    assert metricas["algoritmo"] == "BFS"
    assert metricas["nos_expandidos"] == len(livres)
    assert metricas["tempo_ms"] >= 0


def test_bfs_prefere_desconhecidas():
    estado = novo_jogo(n_pares=4, modo="jogador")
    livres = estado.tabuleiro.posicoes_livres()
    # marca metade como conhecida
    memoria = {livres[0]: "X", livres[1]: "Y"}
    estado.memoria_bots["bot"] = memoria
    jogada, info = escolher_jogada_bfs(estado, bot_id="bot")
    assert jogada is not None
    pos1, pos2 = jogada
    assert pos1 in set(livres)
    assert pos2 in set(livres)
    assert pos1 != pos2
    # deve priorizar desconhecidas
    assert pos1 not in memoria
    assert pos2 not in memoria
    assert info["algoritmo"] == "BFS"


def test_bfs_nao_escolhe_carta_encontrada():
    estado = novo_jogo(n_pares=4, modo="jogador")
    livres = estado.tabuleiro.posicoes_livres()
    # encontra um par real
    por_simbolo = {}
    for pos, carta in estado.tabuleiro.cartas.items():
        por_simbolo.setdefault(carta.simbolo, []).append(pos)
    par = next(v for v in por_simbolo.values() if len(v) == 2)
    aplicar_jogada(estado, par[0], par[1])
    jogada, info = escolher_jogada_bfs(estado, bot_id="bot")
    assert jogada is not None
    pos1, pos2 = jogada
    encontrados = {p for p, c in estado.tabuleiro.cartas.items() if c.encontrada}
    assert pos1 not in encontrados
    assert pos2 not in encontrados


def test_astar_encontra_par_conhecido():
    estado = novo_jogo(n_pares=4, modo="jogador")
    livres = estado.tabuleiro.posicoes_livres()
    # monta memoria com um par conhecido
    por_simbolo = {}
    for pos, carta in estado.tabuleiro.cartas.items():
        por_simbolo.setdefault(carta.simbolo, []).append(pos)
    simbolo, par = next((s, v) for s, v in por_simbolo.items() if len(v) == 2)
    estado.memoria_bots["bot"] = {par[0]: simbolo, par[1]: simbolo}
    jogada, info = escolher_jogada_astar(estado, bot_id="bot")
    assert jogada == tuple(par) or set(jogada) == set(par)
    assert info["algoritmo"] == "A*"
    assert info["motivo"] == "par_conhecido"


def test_astar_retorna_jogada_valida_sem_memoria():
    estado = novo_jogo(n_pares=4, modo="jogador")
    jogada, info = escolher_jogada_astar(estado, bot_id="bot")
    livres = set(estado.tabuleiro.posicoes_livres())
    assert jogada is not None
    pos1, pos2 = jogada
    assert pos1 in livres and pos2 in livres and pos1 != pos2
    assert info["algoritmo"] == "A*"
    assert info["nos_expandidos"] > 0


def test_astar_ranking_ordena_por_f():
    estado = novo_jogo(n_pares=4, modo="jogador")
    ranking, metricas = astar_ranking(estado.tabuleiro, {})
    fs = [item["f"] for item in ranking]
    assert fs == sorted(fs)
    assert metricas["algoritmo"] == "A*"
