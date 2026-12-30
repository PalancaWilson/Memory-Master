"""Adaptador de acções humanas para o contrato comum dos agentes."""

from typing import Any

from agents.base_agent import Accao, Agente


class AgenteHumano(Agente):
    """Valida a jogada fornecida pela interface; não lê cartas escondidas."""

    def __init__(self, nome: str = "Humano") -> None:
        super().__init__(nome)

    def decidir(self, estado: Any, accao: Accao | None = None) -> Accao | None:  # type: ignore[override]
        """Devolve a acção da interface, ou ``None`` enquanto não for fornecida."""
        if accao is None:
            return None
        tabuleiro = getattr(estado, "tabuleiro", None)
        cartas = getattr(tabuleiro, "cartas", None)
        if not isinstance(cartas, dict):
            raise ValueError("O estado deve conter tabuleiro.cartas como dicionário.")

        pos1, pos2 = accao
        if pos1 == pos2:
            raise ValueError("A jogada humana deve seleccionar duas posições diferentes.")
        for posicao in accao:
            carta = cartas.get(posicao)
            if carta is None or carta.encontrada or carta.virada:
                raise ValueError(f"Posição indisponível: {posicao}.")
        return accao

    def agir(self, estado: Any, accao: Accao | None = None) -> Accao | None:  # type: ignore[override]
        """Actualiza a observação e valida a acção fornecida pela interface."""
        self.actualizar_conhecimento(estado)
        return self.decidir(estado, accao)
