"""
game.py – Regras, tabuleiro, estados e pontuação do Memory Master.
"""

import random


class Carta:
    def __init__(self, simbolo):
        self.simbolo = simbolo
        self.virada = False
        self.encontrada = False

    def __repr__(self):
        estado = "E" if self.encontrada else ("V" if self.virada else "?")
        return f"[{self.simbolo}{estado}]"


class Tabuleiro:
    def __init__(self, n_pares, dificuldade=1):
        self.n_pares = n_pares
        self.dificuldade = dificuldade
        self.cartas = {}  # pos -> Carta
        self._gerar()

    def _gerar(self):
        """Gera pares e distribui pelas posicoes da grelha (usa CSP do Palanca)."""
        # Tenta gerar com CSP (respeita restricoes por dificuldade)
        try:
            from agents.csp import generate_board_csp

            resultado = generate_board_csp(self.n_pares, dificuldade=self.dificuldade)
            atribuicao = resultado.get("posicoes", {})
            for pos, simbolo in atribuicao.items():
                self.cartas[pos] = Carta(simbolo)
            if len(self.cartas) == self.n_pares * 2:
                return
            # Se algo falhar, cai no fallback abaixo
            self.cartas = {}
        except Exception:
            self.cartas = {}

        # Fallback: geracao aleatoria simples
        simbolos = [chr(0x2660 + i) for i in range(self.n_pares)]  # ♠ ♡ ♢ ♣ ...
        baralho = simbolos * 2
        random.shuffle(baralho)

        # Grelha rectangular: colunas x linhas
        n = len(baralho)
        colunas = 4 if n <= 16 else 6
        linhas = (n + colunas - 1) // colunas

        idx = 0
        for lin in range(linhas):
            for col in range(colunas):
                if idx < n:
                    self.cartas[(lin, col)] = Carta(baralho[idx])
                    idx += 1

    def revelar(self, pos):
        """Vira uma carta (se ainda não estiver virada nem encontrada)."""
        carta = self.cartas.get(pos)
        if carta and not carta.virada and not carta.encontrada:
            carta.virada = True
            return True
        return False

    def verificar_par(self, pos1, pos2):
        """Verifica se duas posições formam par. Marca como encontradas se sim."""
        if pos1 == pos2:
            return False
        c1 = self.cartas.get(pos1)
        c2 = self.cartas.get(pos2)
        if not c1 or not c2:
            return False
        if c1.simbolo == c2.simbolo and not c1.encontrada and not c2.encontrada:
            c1.encontrada = True
            c2.encontrada = True
            c1.virada = True
            c2.virada = True
            return True
        return False

    def esconder(self, pos1, pos2):
        """Vira duas cartas para baixo (quando não formam par)."""
        for pos in (pos1, pos2):
            carta = self.cartas.get(pos)
            if carta and not carta.encontrada:
                carta.virada = False

    def pares_encontrados(self):
        return sum(1 for c in self.cartas.values() if c.encontrada) // 2

    def fim_de_jogo(self):
        return self.pares_encontrados() == self.n_pares

    def posicoes_livres(self):
        """Posições de cartas ainda não encontradas."""
        return [pos for pos, c in self.cartas.items() if not c.encontrada]


class EstadoJogo:
    def __init__(self, n_pares, dificuldade=1, modo="jogador"):
        self.tabuleiro = Tabuleiro(n_pares, dificuldade)
        self.turno = "humano"  # "humano" ou "bot" (no Modo Demonstração: "bot_a" / "bot_b")
        self.modo = modo
        self.pontuacao = {"humano": 0, "bot": 0}
        self.memoria_bots = {"bot_a": {}, "bot_b": {}}
        self.nivel_detectado = None
        self.historico = []
        self.primeira_carta = None  # pos da primeira carta virada na jogada actual
        self.ultima_decisao = ""

    def __repr__(self):
        return (f"EstadoJogo(modo={self.modo}, turno={self.turno}, "
                f"pares={self.tabuleiro.pares_encontrados()}/{self.tabuleiro.n_pares}, "
                f"pontuacao={self.pontuacao})")


def novo_jogo(n_pares=8, dificuldade=1, modo="jogador"):
    return EstadoJogo(n_pares, dificuldade, modo)


def aplicar_jogada(estado, pos1, pos2):
    """
    Aplica uma jogada completa (duas cartas).
    Devolve (estado, resultado) onde resultado é "par" ou "erro".
    """
    # Revelar as duas cartas
    estado.tabuleiro.revelar(pos1)
    estado.tabuleiro.revelar(pos2)

    if estado.tabuleiro.verificar_par(pos1, pos2):
        # Par encontrado: pontua e mantém o turno
        if estado.turno in estado.pontuacao:
            estado.pontuacao[estado.turno] += 1
        estado.historico.append((estado.turno, pos1, pos2, "par"))
        resultado = "par"
        # mantém o turno (quem acertou continua)
    else:
        # Erro: esconde as cartas e passa o turno
        estado.tabuleiro.esconder(pos1, pos2)
        estado.historico.append((estado.turno, pos1, pos2, "erro"))
        resultado = "erro"
        if estado.modo == "jogador":
            estado.turno = "bot" if estado.turno == "humano" else "humano"
        else:  # Modo Demonstração
            estado.turno = "bot_b" if estado.turno == "bot_a" else "bot_a"

    estado.primeira_carta = None
    return estado, resultado


# ------------------------------------------------------------
# Teste rápido no terminal (sem Pygame)
# ------------------------------------------------------------
if __name__ == "__main__":
    estado = novo_jogo(n_pares=4, modo="jogador")
    print("Tabuleiro inicial:")
    for pos, carta in estado.tabuleiro.cartas.items():
        print(pos, carta)

    # Revelar duas cartas (escolhe as duas primeiras posições livres)
    livres = estado.tabuleiro.posicoes_livres()
    p1, p2 = livres[0], livres[1]
    estado, res = aplicar_jogada(estado, p1, p2)
    print(f"\nJogada {p1} vs {p2} -> {res}")
    print("Estado:", estado)

    # Revelar um par conhecido (se existir)
    simbolos = {}
    for pos, c in estado.tabuleiro.cartas.items():
        simbolos.setdefault(c.simbolo, []).append(pos)
    for s, posicoes in simbolos.items():
        if len(posicoes) == 2:
            estado, res = aplicar_jogada(estado, posicoes[0], posicoes[1])
            print(f"\nPar forçado {posicoes[0]} vs {posicoes[1]} ({s}) -> {res}")
            print("Estado:", estado)
            break