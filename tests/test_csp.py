import pytest
from agents.csp import generate_board_csp, _gerar_posicoes


def test_csp_gera_pares_corretos():
    res = generate_board_csp(n_pares=6, dificuldade=1, seed=42)
    posicoes = res["posicoes"]
    assert len(posicoes) == 12
    # cada simbolo exatamente 2x
    contagem = {}
    for s in posicoes.values():
        contagem[s] = contagem.get(s, 0) + 1
    assert all(v == 2 for v in contagem.values())
    assert len(contagem) == 6


def test_csp_dificuldade_2_sem_adjacentes_iguais():
    res = generate_board_csp(n_pares=8, dificuldade=2, seed=10)
    posicoes = res["posicoes"]
    pos_set = set(posicoes.keys())
    for pos, simbolo in posicoes.items():
        lin, col = pos
        for dlin, dcol in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            viz = (lin + dlin, col + dcol)
            if viz in pos_set:
                assert posicoes[viz] != simbolo, f"adjacentes iguais em {pos} e {viz}"


def test_csp_dificuldade_3_sem_mesma_linha_coluna():
    res = generate_board_csp(n_pares=6, dificuldade=3, seed=7)
    posicoes = res["posicoes"]
    por_simbolo = {}
    for pos, s in posicoes.items():
        por_simbolo.setdefault(s, []).append(pos)
    for s, pares in por_simbolo.items():
        assert len(pares) == 2
        a, b = pares
        assert a[0] != b[0], f"mesma linha para {s}: {pares}"
        assert a[1] != b[1], f"mesma coluna para {s}: {pares}"
        # tambem nao adjacentes
        dist = abs(a[0]-b[0]) + abs(a[1]-b[1])
        assert dist != 1


def test_csp_deterministico_com_seed():
    a = generate_board_csp(n_pares=6, dificuldade=2, seed=99)
    b = generate_board_csp(n_pares=6, dificuldade=2, seed=99)
    assert a["posicoes"] == b["posicoes"]


def test_csp_posicoes_compativeis_com_grelha():
    posicoes, linhas, colunas = _gerar_posicoes(8)
    res = generate_board_csp(n_pares=8, dificuldade=1, seed=1)
    assert set(res["posicoes"].keys()) == set(posicoes)
    assert res["linhas"] == linhas
    assert res["colunas"] == colunas
