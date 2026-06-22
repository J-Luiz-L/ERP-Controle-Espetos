"""Model: Pedido — encomendas do dia que serão descontadas do estoque."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Pedido:
    id: int
    espeto_id: int
    quantidade: int
    cliente: Optional[str]
    observacao: Optional[str]
    funcionario_id: Optional[int]
    data: str
    registrado_em: str

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row["id"],
            espeto_id=row["espeto_id"],
            quantidade=row["quantidade"],
            cliente=row["cliente"],
            observacao=row["observacao"],
            funcionario_id=row["funcionario_id"],
            data=row["data"],
            registrado_em=row["registrado_em"],
        )