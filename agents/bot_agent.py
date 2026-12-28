"""Bot de memória com política adaptável e decisões explicáveis."""

from collections import defaultdict
import random
from typing import Any

from agents.base_agent import Accao, Agente, Posicao


_POLITICAS = {
    "INICIANTE": {"limite_memoria": 4, "exploracao": 0.85},
    "INTERMEDIARIO": {"limite_memoria": 10, "exploracao": 0.50},
    "AVANCADO": {"limite_memoria": None, "exploracao": 0.10},
}


class AgenteBot(Agente):
    """Memoriza cartas que observou e escolhe jogadas sem consultar ocultas.

    ``limite_memoria`` limita cartas não confirmadas que o bot consegue reter.
    ``exploracao`` controla a probabilidade de começar por uma posição ainda
    desconhecida quando não existe um par conhecido.
    """

    def __init__(
        self,
        nome: str = "Bot",
        nivel: str = "INTERMEDIARIO",
        *,
        limite_memoria: int | None = None,
        exploracao: float | None = None,
        random_seed: int | None = None,
    ) -> None:
        super().__init__(nome)
        self._rng = random.Random(random_seed)
        self._ordem_memoria: dict[Posicao, int] = {}
        self._contador_observacoes = 0
        self.logs_decisao: list[dict[str, str | Accao]] = []
        self.ultimo_log: dict[str, str | Accao] | None = None
        self.configurar_nivel(nivel, limite_memoria=limite_memoria, exploracao=exploracao)

    def configurar_nivel(
        self,
        nivel: str,
        *,
        limite_memoria: int | None = None,
        exploracao: float | None = None,
    ) -> None:
        nivel_normalizado = nivel.strip().upper().replace("É", "E").replace("Í", "I")
        if nivel_normalizado == "INTERMEDIO":
            nivel_normalizado = "INTERMEDIARIO"
        if nivel_normalizado not in _POLITICAS:
            raise ValueError(f"Nível desconhecido: {nivel!r}.")
        politica = _POLITICAS[nivel_normalizado]
        capacidade = politica["limite_memoria"] if limite_memoria is None else limite_memoria
        taxa_exploracao = politica["exploracao"] if exploracao is None else exploracao
        if capacidade is not None and (not isinstance(capacidade, int) or capacidade < 0):
            raise ValueError("limite_memoria deve ser um inteiro não negativo ou None.")
        if not isinstance(taxa_exploracao, (int, float)) or not 0 <= taxa_exploracao <= 1:
            raise ValueError("exploracao deve estar entre 0 e 1.")
        self.nivel = nivel_normalizado
        self.limite_memoria = capacidade
        self.exploracao = float(taxa_exploracao)
        self._aplicar_limite_memoria()

    def actualizar_memoria(self, estado: Any, observacao=None) -> None:  # type: ignore[override]
        observacao = self.perceber(estado) if observacao is None else observacao
        for posicao in observacao:
            self._contador_observacoes += 1
            self._ordem_memoria[posicao] = self._contador_observacoes
        super().actualizar_memoria(estado, observacao)
        self._aplicar_limite_memoria(estado)

    def _aplicar_limite_memoria(self, estado: Any | None = None) -> None:
        if self.limite_memoria is None:
            return
        encontradas: set[Posicao] = set()
        if estado is not None:
            encontradas = {
                posicao
                for posicao, carta in estado.tabuleiro.cartas.items()
                if carta.encontrada
            }
        retidas = [pos for pos in self.memoria if pos not in encontradas]
        excesso = len(retidas) - self.limite_memoria
        if excesso <= 0:
            return
        mais_antigas = sorted(retidas, key=lambda pos: self._ordem_memoria.get(pos, 0))
        for posicao in mais_antigas[:excesso]:
            self.memoria.pop(posicao, None)
            self._ordem_memoria.pop(posicao, None)

    def decidir(self, estado: Any) -> Accao | None:
        cartas = getattr(getattr(estado, "tabuleiro", None), "cartas", None)
        if not isinstance(cartas, dict):
            raise ValueError("O estado deve conter tabuleiro.cartas como dicionário.")
        livres = [
            pos for pos, carta in cartas.items()
            if not carta.encontrada and not carta.virada
        ]
        if len(livres) < 2:
            self.ultimo_log = None
            return None

        grupos: dict[str, list[Posicao]] = defaultdict(list)
        for posicao in livres:
            simbolo = self.memoria.get(posicao)
            if simbolo is not None:
                grupos[simbolo].append(posicao)
        pares = [posicoes for posicoes in grupos.values() if len(posicoes) >= 2]
        if pares:
            par = min(pares, key=lambda posicoes: min(self._ordem_memoria.get(p, 0) for p in posicoes[:2]))
            accao = (par[0], par[1])
            justificacao = "par conhecido na memória; jogar as duas posições observadas."
        else:
            desconhecidas = [pos for pos in livres if pos not in self.memoria]
            conhecidas_isoladas = [pos for pos in livres if pos in self.memoria]
            if conhecidas_isoladas and desconhecidas and self._rng.random() >= self.exploracao:
                primeira = self._rng.choice(conhecidas_isoladas)
                segunda = self._rng.choice([pos for pos in livres if pos != primeira])
                justificacao = (
                    f"exploração {self.exploracao:.0%}: usar uma carta lembrada "
                    "como primeira tentativa de correspondência."
                )
            elif len(desconhecidas) >= 2:
                primeira, segunda = self._rng.sample(desconhecidas, 2)
                justificacao = (
                    f"exploração {self.exploracao:.0%}: revelar duas posições ainda "
                    "desconhecidas; não há par conhecido."
                )
            else:
                primeira, segunda = self._rng.sample(livres, 2)
                justificacao = "não há duas posições desconhecidas disponíveis; escolher cartas livres."
            accao = (primeira, segunda)

        log: dict[str, str | Accao] = {
            "nivel": self.nivel,
            "accao": accao,
            "justificacao": justificacao,
        }
        self.ultimo_log = log
        self.logs_decisao.append(log)
        return accao
