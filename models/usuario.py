"""Model: Usuario — quem faz login no sistema (funcionário ou patrão)."""

from dataclasses import dataclass


@dataclass
class Usuario:
    id: int
    nome: str
    login: str
    senha_hash: str
    tipo: str  # 'funcionario' ou 'patrao'
    ativo: bool

    @property
    def is_patrao(self) -> bool:
        return self.tipo == "patrao"

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            id=row["id"],
            nome=row["nome"],
            login=row["login"],
            senha_hash=row["senha_hash"],
            tipo=row["tipo"],
            ativo=bool(row["ativo"]),
        )