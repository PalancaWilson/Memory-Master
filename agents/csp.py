"""CSP: gera tabuleiro com MRV + forward checking (Palanca)."""

import random


def _gerar_posicoes(n_pares):
    """Posições da grelha (4 colunas até 16 cartas, senão 6)."""
    total_cartas = n_pares * 2
    colunas = 4 if total_cartas <= 16 else 6
    linhas = (total_cartas + colunas - 1) // colunas
    posicoes = [(indice // colunas, indice % colunas) for indice in range(total_cartas)]
    return posicoes, linhas, colunas


def _simbolos(n_pares):
    """Um símbolo por par: ♠ ♡ ♢ ♣ ..."""
    return [chr(0x2660 + indice) for indice in range(n_pares)]


def _conflitos(posicao, todas_posicoes, dificuldade):
    """Posições que não podem receber o mesmo símbolo."""
    linha, coluna = posicao
    if dificuldade >= 3:
        return [
            outra for outra in todas_posicoes
            if outra != posicao and (outra[0] == linha or outra[1] == coluna)
        ]
    if dificuldade >= 2:
        return [
            (linha + deslocamento_linha, coluna + deslocamento_coluna)
            for deslocamento_linha, deslocamento_coluna in ((1, 0), (-1, 0), (0, 1), (0, -1))
            if (linha + deslocamento_linha, coluna + deslocamento_coluna) in todas_posicoes
        ]
    return []


def _propagar(atribuicao, contagem, dominios, posicao, simbolo, conflitos, todas_posicoes):
    """Forward checking: retira 'simbolo' dos domínios que deixaram de o poder ter."""
    if contagem.get(simbolo, 0) > 2:
        return False

    alvo = conflitos[posicao] if contagem[simbolo] == 1 else todas_posicoes
    for outra_posicao in alvo:
        if outra_posicao in atribuicao:
            continue
        dominios[outra_posicao].discard(simbolo)
        if not dominios[outra_posicao]:
            return False
    return True


def _escolher_mrv(atribuicao, dominios):
    """MRV: escolhe a posição livre com menos valores possíveis."""
    return min(
        (posicao for posicao in dominios if posicao not in atribuicao),
        key=lambda posicao: (len(dominios[posicao]), posicao),
    )


def _backtrack(posicoes, simbolos, atribuicao, contagem, dominios,
               conflitos, dificuldade, gerador_aleatorio):
    """Backtracking com MRV e forward checking."""
    if len(atribuicao) == len(posicoes):
        return True

    posicao_atual = _escolher_mrv(atribuicao, dominios)
    valores = sorted(dominios[posicao_atual])
    gerador_aleatorio.shuffle(valores)

    for simbolo in valores:
        dominios_filhos = {posicao: set(valores_possiveis) for posicao, valores_possiveis in dominios.items()}
        atribuicao[posicao_atual] = simbolo
        contagem[simbolo] = contagem.get(simbolo, 0) + 1
        if (_propagar(atribuicao, contagem, dominios_filhos, posicao_atual,
                      simbolo, conflitos, posicoes)
                and _backtrack(posicoes, simbolos, atribuicao, contagem, dominios_filhos,
                               conflitos, dificuldade, gerador_aleatorio)):
            return True
        del atribuicao[posicao_atual]
        contagem[simbolo] -= 1
    return False


def generate_board_csp(n_pares, dificuldade=1, seed=None, max_tentativas=200):
    """Gera o tabuleiro. Devolve posicoes, linhas, colunas e metricas."""
    if n_pares < 1:
        raise ValueError("n_pares deve ser >= 1")

    posicoes, linhas, colunas = _gerar_posicoes(n_pares)
    simbolos = _simbolos(n_pares)
    gerador_aleatorio = random.Random(seed)

    # Dificuldade 1: só baralhar os pares
    if dificuldade <= 1:
        baralho = simbolos * 2
        gerador_aleatorio.shuffle(baralho)
        atribuicao = dict(zip(posicoes, baralho))
        algoritmo = "CSP-backtracking"
        tentativas = 1
    else:
        # Dificuldade 2 ou 3: MRV + forward checking
        conflitos = {posicao: set(_conflitos(posicao, posicoes, dificuldade)) for posicao in posicoes}
        dominios_iniciais = {posicao: set(simbolos) for posicao in posicoes}
        atribuicao, algoritmo, tentativas = {}, "CSP-fallback", max_tentativas
        for tentativa in range(1, max_tentativas + 1):
            atribuicao, contagem = {}, {}
            semente_tentativa = None if seed is None else seed + tentativa
            gerador_tentativa = random.Random(semente_tentativa)
            dominios = {posicao: set(valores) for posicao, valores in dominios_iniciais.items()}
            if _backtrack(posicoes, simbolos, atribuicao, contagem, dominios,
                          conflitos, dificuldade, gerador_tentativa):
                algoritmo = "CSP-MRV-FC"
                tentativas = tentativa
                break
        else:
            baralho = simbolos * 2
            gerador_aleatorio.shuffle(baralho)
            atribuicao = dict(zip(posicoes, baralho))

    return {
        "posicoes": atribuicao,
        "linhas": linhas,
        "colunas": colunas,
        "n_pares": n_pares,
        "dificuldade": dificuldade,
        "tentativas": tentativas,
        "algoritmo": algoritmo,
    }
