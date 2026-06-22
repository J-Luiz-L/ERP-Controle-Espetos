"""Model: Funcionario — dados específicos de quem produz espetinhos."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Funcionario:
    id: int
    usuario_id: int
    cargo: Optional[str]
    ativo: bool
    nome: Optional[str] = None  # preenchido quando vem de um JOIN com usuarios

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row["id"],
            usuario_id=row["usuario_id"],
            cargo=row["cargo"] if "cargo" in row.keys() else None,
            ativo=bool(row["ativo"]),
            nome=row["nome"] if "nome" in row.keys() else None,
        )