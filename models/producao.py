"""Model: Producao — registro individual de espetinhos produzidos."""

from dataclasses import dataclass


@dataclass
class Producao:
    id: int
    funcionario_id: int
    espeto_id: int
    quantidade: int
    data: str
    registrado_em: str

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row["id"],
            funcionario_id=row["funcionario_id"],
            espeto_id=row["espeto_id"],
            quantidade=row["quantidade"],
            data=row["data"],
            registrado_em=row["registrado_em"],
        )