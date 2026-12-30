"""Demo visual (Tkinter) das etapas do Palanca. Executar: python demo_palanca.py"""
import tkinter as tk
from tkinter import ttk

from game import novo_jogo
from agents.search import bfs_ordem_exploracao, escolher_jogada_bfs, astar_ranking, escolher_jogada_astar
from agents.csp import generate_board_csp
from agents.inference import inferir_jogada, _construir_factos, _forward_chaining


class DemoPalanca(tk.Tk):
    CASOS = [
        "INFERENCIA - par certo pela memoria",
        "BFS - explorador (sem memoria)",
        "A* - par conhecido na memoria",
        "A* - exploracao por heuristica",
        "CSP - dificuldade 1",
        "CSP - dificuldade 2",
        "CSP - dificuldade 3",
    ]

    def __init__(self):
        super().__init__()
        self.title("Memory Master - Palanca")
        self.geometry("1000x620")
        self.configure(bg="#1f2236")
        self.memoria = {}
        self.caso_var = tk.StringVar(value=self.CASOS[0])
        self._ui()
        self.novo_caso()

    def _ui(self):
        topo = tk.Frame(self, bg="#1f2236")
        topo.pack(fill="x", padx=12, pady=10)
        tk.Label(topo, text="Palanca: Pesquisa + Inferencia + CSP",
                 bg="#1f2236", fg="#f0f2fa", font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Combobox(topo, textvariable=self.caso_var, values=self.CASOS,
                     state="readonly", width=48).pack(side="left", padx=12)
        ttk.Button(topo, text="Executar", command=self.executar).pack(side="left")

        corpo = tk.Frame(self, bg="#1f2236")
        corpo.pack(fill="both", expand=True, padx=12, pady=6)
        self.tabuleiro = tk.Frame(corpo, bg="#2a2f4a", padx=14, pady=14)
        self.tabuleiro.pack(side="left", anchor="nw")
        self.texto = tk.Text(corpo, bg="#16192a", fg="#e8ebf5", font=("Consolas", 10), wrap="word")
        self.texto.pack(side="right", fill="both", expand=True, padx=(10, 0))

    def log(self, *linhas):
        for linha in linhas:
            self.texto.insert("end", str(linha) + "\n")
        self.texto.see("end")

    def _desenhar(self, atribuicao=None, destaque=(), escolhidas=()):
        for widget in self.tabuleiro.winfo_children():
            widget.destroy()
        posicoes = list(atribuicao or self.estado.tabuleiro.cartas.keys())
        colunas = max(posicao[1] for posicao in posicoes) + 1
        linhas = max(posicao[0] for posicao in posicoes) + 1
        for linha in range(linhas):
            for coluna in range(colunas):
                posicao = (linha, coluna)
                if atribuicao is not None:
                    simbolo = atribuicao.get(posicao)
                    if simbolo is None:
                        continue
                    cor, texto = "#3a4878", simbolo
                else:
                    carta = self.estado.tabuleiro.cartas.get(posicao)
                    if carta is None:
                        continue
                    cor, texto = "#3a4878", "?"
                    if posicao in escolhidas:
                        cor, texto = "#4fa86e", carta.simbolo
                    elif posicao in destaque:
                        cor = "#d8a84a"
                        texto = carta.simbolo if posicao in self.memoria else "?"
                    elif posicao in self.memoria:
                        cor, texto = "#5a6ea8", carta.simbolo
                tk.Label(self.tabuleiro, text=texto, width=4, height=2, bg=cor,
                         fg="#f0f2fa", font=("Segoe UI Emoji", 18), relief="ridge").grid(
                             row=linha, column=coluna, padx=4, pady=4)

    def novo_caso(self):
        self.memoria = {}
        self.estado = novo_jogo(n_pares=6)
        caso = self.caso_var.get()
        if caso.startswith("INFERENCIA") or caso.startswith("A* - par"):
            por_simbolo = {}
            for posicao, carta in self.estado.tabuleiro.cartas.items():
                por_simbolo.setdefault(carta.simbolo, []).append(posicao)
            simbolo, par = next(
                (simbolo, posicoes) for simbolo, posicoes in por_simbolo.items() if len(posicoes) == 2
            )
            self.memoria = {par[0]: simbolo, par[1]: simbolo}
        self.estado.memoria_bots["bot"] = dict(self.memoria)
        self.texto.delete("1.0", "end")
        self.log("Caso:", caso, "\nClique em Executar.")
        self._desenhar()

    def executar(self):
        self.texto.delete("1.0", "end")
        caso = self.caso_var.get()
        if caso.startswith("INFERENCIA"):
            jogada, informacao = inferir_jogada(self.estado, "bot")
            factos, _ = _construir_factos(self.estado, "bot")
            conclusoes, _ = _forward_chaining(factos)
            self.log("INFERENCIA (forward chaining)", "Factos:", factos,
                     "Conclusoes:", conclusoes, "Jogada:", jogada, "Motivo:", informacao["motivo"])
            self._desenhar(destaque=self.memoria, escolhidas=jogada or ())
        elif caso.startswith("BFS"):
            ordem, metricas = bfs_ordem_exploracao(self.estado.tabuleiro, self.memoria)
            jogada, informacao = escolher_jogada_bfs(self.estado, "bot")
            self.log("BFS (explorador)", "Ordem:", ordem, "Jogada:", jogada,
                     "Motivo:", informacao["motivo"], "Nos:", metricas["nos_expandidos"])
            self._desenhar(destaque=ordem[:4], escolhidas=jogada or ())
        elif caso.startswith("A*"):
            jogada, informacao = escolher_jogada_astar(self.estado, "bot")
            ranking, _ = astar_ranking(self.estado.tabuleiro, self.memoria)
            self.log("A* (memorioso)", "Ranking (pos, f, g, h):")
            for entrada in ranking:
                self.log(" ", entrada["pos"], entrada["f"], entrada["g"], entrada["h"])
            self.log("Jogada:", jogada, "| Motivo:", informacao["motivo"])
            self._desenhar(destaque=[entrada["pos"] for entrada in ranking[:4]], escolhidas=jogada or ())
        else:
            dificuldade = 3 if "3" in caso else (2 if "2" in caso else 1)
            resultado = generate_board_csp(n_pares=6, dificuldade=dificuldade)
            self.log("CSP backtracking | dificuldade:", dificuldade,
                     "| tentativas:", resultado["tentativas"], "| algoritmo:", resultado["algoritmo"])
            self._desenhar(atribuicao=resultado["posicoes"])


if __name__ == "__main__":
    DemoPalanca().mainloop()
