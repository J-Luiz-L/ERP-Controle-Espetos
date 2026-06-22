"""Model: Espeto — tipo de espetinho produzido (carne, frango, queijo, ...)."""

from dataclasses import dataclass


@dataclass
class Espeto:
    id: int
    nome: str
    preco_venda: float
    ativo: bool

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row["id"],
            nome=row["nome"],
            preco_venda=row["preco_venda"],
            ativo=bool(row["ativo"]),
        )