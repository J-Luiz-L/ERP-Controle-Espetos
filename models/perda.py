"""Model: Perda — espetinhos ou matéria-prima perdidos (estragou, caiu, etc.)."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Perda:
    id: int
    espeto_id: Optional[int]
    materia_prima_id: Optional[int]
    quantidade: float
    motivo: Optional[str]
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
            materia_prima_id=row["materia_prima_id"],
            quantidade=row["quantidade"],
            motivo=row["motivo"],
            funcionario_id=row["funcionario_id"],
            data=row["data"],
            registrado_em=row["registrado_em"],
        )