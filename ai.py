"""Decisão do bot: inferência -> A* (com crenças) -> BFS, log e CSP (Palanca)."""

import csv
import os
import random
from datetime import datetime

from agents.search import escolher_jogada_astar, escolher_jogada_bfs, comparar_bfs_astar
from agents.csp import generate_board_csp
from agents.inference import inferir_jogada


def escolher_jogada_bot(estado, bot_id="bot", usar_inferencia=True):
    """Escolhe a jogada: 1) inferência, 2) A* com crenças, 3) BFS."""
    if len(estado.tabuleiro.posicoes_livres()) < 2:
        return None, {"algoritmo": "nenhum", "motivo": "poucas_posicoes_livres"}

    if usar_inferencia:
        jogada, informacao = inferir_jogada(estado, bot_id=bot_id)
        if jogada is not None:
            registar_decisao_log(informacao, estado=estado, bot_id=bot_id)
            return jogada, informacao

    for funcao_decisao, nome_algoritmo in ((escolher_jogada_astar, "A*"), (escolher_jogada_bfs, "BFS")):
        jogada, informacao = funcao_decisao(estado, bot_id=bot_id)
        if jogada is not None:
            informacao = {**informacao, "algoritmo": nome_algoritmo}
            registar_decisao_log(informacao, estado=estado, bot_id=bot_id)
            return jogada, informacao

    return None, {"algoritmo": "nenhum", "motivo": "sem_jogada_valida"}


def gerar_tabuleiro_csp(n_pares, dificuldade=1, seed=None):
    """Atalho para gerar um tabuleiro por CSP."""
    return generate_board_csp(n_pares=n_pares, dificuldade=dificuldade, seed=seed)


def registar_decisao_log(informacao, caminho="data/decisions_log.csv", estado=None, bot_id="bot"):
    """Grava a decisão num CSV; falhas não impedem o jogo."""
    try:
        os.makedirs(os.path.dirname(caminho), exist_ok=True)
        arquivo_novo = not os.path.exists(caminho)
        cabecalho_antigo = None
        if not arquivo_novo:
            with open(caminho, "r", newline="", encoding="utf-8") as ficheiro:
                cabecalho_antigo = next(csv.reader(ficheiro), None)
        campos = ["timestamp", "bot_id", "algoritmo", "motivo", "jogada",
                  "probabilidade_par", "nos_expandidos", "tempo_ms",
                  "memoria_tamanho", "pares_encontrados"]
        if cabecalho_antigo and "probabilidade_par" not in cabecalho_antigo:
            campos = [campo for campo in campos if campo in cabecalho_antigo]
        registo = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "bot_id": bot_id,
            "algoritmo": informacao.get("algoritmo"),
            "motivo": informacao.get("motivo"),
            "jogada": str(informacao.get("jogada")),
            "probabilidade_par": informacao.get("probabilidade_par"),
            "nos_expandidos": informacao.get("nos_expandidos"),
            "tempo_ms": informacao.get("tempo_ms"),
            "memoria_tamanho": informacao.get("memoria_tamanho"),
            "pares_encontrados": estado.tabuleiro.pares_encontrados() if estado else None,
        }
        with open(caminho, "a", newline="", encoding="utf-8") as ficheiro:
            escritor = csv.DictWriter(ficheiro, fieldnames=campos, extrasaction="ignore")
            if arquivo_novo:
                escritor.writeheader()
            escritor.writerow(registo)
    except Exception:
        return


def comparar_algoritmos_cenario(n_pares=6, memoria_pares=0, seed=42):
    """Compara BFS e A* com uma memória controlada (para o relatório)."""
    from game import novo_jogo

    estado = novo_jogo(n_pares=n_pares, modo="jogador")
    simbolos = [carta.simbolo for carta in estado.tabuleiro.cartas.values()]
    random.Random(seed).shuffle(simbolos)
    for posicao, simbolo in zip(estado.tabuleiro.cartas, simbolos):
        estado.tabuleiro.cartas[posicao].simbolo = simbolo

    por_simbolo = {}
    for posicao, carta in estado.tabuleiro.cartas.items():
        por_simbolo.setdefault(carta.simbolo, []).append(posicao)
    memoria = {}
    for par in [posicoes for posicoes in por_simbolo.values() if len(posicoes) == 2][:memoria_pares]:
        simbolo = estado.tabuleiro.cartas[par[0]].simbolo
        memoria[par[0]] = memoria[par[1]] = simbolo
    estado.memoria_bots["bot"] = memoria

    resultado = comparar_bfs_astar(estado, bot_id="bot")
    resultado["cenario"] = {
        "n_pares": n_pares,
        "memoria_pares": memoria_pares,
        "memoria_tamanho": len(memoria),
        "seed": seed,
    }
    return resultado
