"""Model: MateriaPrima — estoque de carne/insumos usados nos espetinhos."""

from dataclasses import dataclass


@dataclass
class MateriaPrima:
    id: int
    nome: str
    unidade: str
    estoque_atual: float
    estoque_minimo: float

    @property
    def abaixo_do_minimo(self) -> bool:
        return self.estoque_atual < self.estoque_minimo

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row["id"],
            nome=row["nome"],
            unidade=row["unidade"],
            estoque_atual=row["estoque_atual"],
            estoque_minimo=row["estoque_minimo"],
        )