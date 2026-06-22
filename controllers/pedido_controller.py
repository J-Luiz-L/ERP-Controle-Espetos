"""Controller: lançamento e consulta de pedidos do dia."""

from database.connection import get_connection, write_lock
from utils.helpers import hoje
from utils.validators import validar_quantidade


def registrar_pedido(espeto_id: int, quantidade, cliente=None, observacao=None,
                      funcionario_id=None) -> int:
    quantidade = validar_quantidade(quantidade)
    with write_lock() as conn:
        cur = conn.execute(
            """INSERT INTO pedidos (espeto_id, quantidade, cliente, observacao, funcionario_id)
               VALUES (?,?,?,?,?)""",
            (espeto_id, quantidade, cliente, observacao, funcionario_id),
        )
        return cur.lastrowid


def pedidos_do_dia(data=None):
    data = data or hoje()
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT pe.id, e.nome AS espeto, pe.quantidade, pe.cliente, pe.observacao,
               pe.registrado_em, u.nome AS registrado_por
        FROM pedidos pe
        JOIN espetos e ON e.id = pe.espeto_id
        LEFT JOIN funcionarios f ON f.id = pe.funcionario_id
        LEFT JOIN usuarios u ON u.id = f.usuario_id
        WHERE pe.data = ?
        ORDER BY pe.registrado_em DESC
        """,
        (data,),
    ).fetchall()
    return [dict(r) for r in rows]


def excluir_pedido(pedido_id: int):
    with write_lock() as conn:
        conn.execute("DELETE FROM pedidos WHERE id = ?", (pedido_id,))