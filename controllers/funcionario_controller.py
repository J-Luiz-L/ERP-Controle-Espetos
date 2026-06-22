"""Controller: gestão de funcionários (lista, ranking, ativar/desativar)."""

from database.connection import get_connection, write_lock
from utils.helpers import hoje


def listar_funcionarios(apenas_ativos=True):
    conn = get_connection()
    sql = """
        SELECT f.id, f.cargo, f.ativo, u.id AS usuario_id, u.nome, u.login
        FROM funcionarios f
        JOIN usuarios u ON u.id = f.usuario_id
    """
    if apenas_ativos:
        sql += " WHERE f.ativo = 1"
    sql += " ORDER BY u.nome"
    return [dict(r) for r in conn.execute(sql).fetchall()]


def obter_funcionario_por_usuario(usuario_id: int):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM funcionarios WHERE usuario_id = ?", (usuario_id,)
    ).fetchone()
    return dict(row) if row else None


def definir_status(funcionario_id: int, ativo: bool):
    with write_lock() as conn:
        conn.execute(
            "UPDATE funcionarios SET ativo = ? WHERE id = ?",
            (1 if ativo else 0, funcionario_id),
        )


def ranking_funcionarios(data_inicio=None, data_fim=None):
    """Ranking de produção por funcionário em um período (padrão: hoje)."""
    data_inicio = data_inicio or hoje()
    data_fim = data_fim or data_inicio
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT u.nome AS funcionario, COALESCE(SUM(p.quantidade), 0) AS total
        FROM funcionarios f
        JOIN usuarios u ON u.id = f.usuario_id
        LEFT JOIN producao p
            ON p.funcionario_id = f.id AND p.data BETWEEN ? AND ?
        WHERE f.ativo = 1
        GROUP BY f.id
        ORDER BY total DESC, u.nome
        """,
        (data_inicio, data_fim),
    ).fetchall()
    return [dict(r) for r in rows]