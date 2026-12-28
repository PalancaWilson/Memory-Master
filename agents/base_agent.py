"""Contrato comum dos agentes e ciclo perceber–decidir–actuar."""

from abc import ABC, abstractmethod
from typing import Any, TypeAlias

Posicao: TypeAlias = tuple[int, int]
Accao: TypeAlias = tuple[Posicao, Posicao]


class Agente(ABC):
    """Agente base que observa apenas o que está visível no estado do jogo."""

    def __init__(self, nome: str) -> None:
        self.nome = nome
        self.memoria: dict[Posicao, str] = {}
        self.pares_confirmados: set[frozenset[Posicao]] = set()
        self.historico_tentativas: list[dict[str, Any]] = []

    def perceber(self, estado: Any) -> dict[Posicao, tuple[str, bool]]:
        """Devolve posições e símbolos apenas das cartas viradas/encontradas."""
        tabuleiro = getattr(estado, "tabuleiro", None)
        cartas = getattr(tabuleiro, "cartas", None)
        if not isinstance(cartas, dict):
            raise ValueError("O estado deve conter tabuleiro.cartas como dicionário.")

        observacao: dict[Posicao, tuple[str, bool]] = {}
        for posicao, carta in cartas.items():
            if getattr(carta, "virada", False) or getattr(carta, "encontrada", False):
                simbolo = getattr(carta, "simbolo", None)
                if simbolo is not None:
                    observacao[posicao] = (str(simbolo), bool(getattr(carta, "encontrada", False)))
        return observacao

    def actualizar_memoria(self, estado: Any, observacao: dict[Posicao, tuple[str, bool]] | None = None) -> None:
        """Aprende símbolos revelados e regista pares que o tabuleiro confirma."""
        observacao = self.perceber(estado) if observacao is None else observacao
        grupos_encontrados: dict[str, list[Posicao]] = {}
        for posicao, (simbolo, encontrada) in observacao.items():
            self.memoria[posicao] = simbolo
            if encontrada:
                grupos_encontrados.setdefault(simbolo, []).append(posicao)

        for posicoes in grupos_encontrados.values():
            if len(posicoes) >= 2:
                self.pares_confirmados.add(frozenset(posicoes[:2]))

    def actualizar_conhecimento(self, estado: Any) -> dict[Posicao, tuple[str, bool]]:
        """Executa a fase de percepção e actualização de conhecimento."""
        observacao = self.perceber(estado)
        self.actualizar_memoria(estado, observacao)
        return observacao

    def registar_resultado(self, accao: Accao, resultado: str) -> None:
        """Guarda o resultado conhecido da tentativa; aceita ``par`` ou ``erro``."""
        if resultado not in {"par", "erro"}:
            raise ValueError("resultado deve ser 'par' ou 'erro'.")
        pos1, pos2 = accao
        if pos1 == pos2:
            raise ValueError("Uma tentativa deve usar duas posições diferentes.")
        self.historico_tentativas.append({"accao": accao, "resultado": resultado})
        if resultado == "par":
            self.pares_confirmados.add(frozenset((pos1, pos2)))

    @abstractmethod
    def decidir(self, estado: Any) -> Accao | None:
        """Escolhe duas posições; ``None`` indica que não há jogada legal."""

    def agir(self, estado: Any) -> Accao | None:
        """Ciclo padrão: perceber, actualizar memória e devolver a decisão."""
        self.actualizar_conhecimento(estado)
        return self.decidir(estado)
