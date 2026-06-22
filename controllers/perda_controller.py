"""Controller: registro de perdas (espetos prontos ou matéria-prima)."""

from database.connection import get_connection, write_lock
from utils.helpers import hoje
from utils.validators import validar_quantidade, ValidationError


def registrar_perda(quantidade, motivo=None, funcionario_id=None,
                     espeto_id=None, materia_prima_id=None) -> int:
    if not espeto_id and not materia_prima_id:
        raise ValidationError("Informe um espeto ou uma matéria-prima para registrar a perda.")

    quantidade = validar_quantidade(quantidade, permitir_decimal=bool(materia_prima_id))

    with write_lock() as conn:
        cur = conn.execute(
            """INSERT INTO perdas (espeto_id, materia_prima_id, quantidade, motivo, funcionario_id)
               VALUES (?,?,?,?,?)""",
            (espeto_id, materia_prima_id, quantidade, motivo, funcionario_id),
        )
        # Se a perda foi de matéria-prima, debita do estoque também
        if materia_prima_id:
            conn.execute(
                "UPDATE materias_primas SET estoque_atual = estoque_atual - ? WHERE id = ?",
                (quantidade, materia_prima_id),
            )
        return cur.lastrowid


def perdas_do_dia(data=None):
    data = data or hoje()
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT pd.id, pd.quantidade, pd.motivo, pd.registrado_em,
               e.nome AS espeto, mp.nome AS materia_prima, mp.unidade,
               u.nome AS registrado_por
        FROM perdas pd
        LEFT JOIN espetos e ON e.id = pd.espeto_id
        LEFT JOIN materias_primas mp ON mp.id = pd.materia_prima_id
        LEFT JOIN funcionarios f ON f.id = pd.funcionario_id
        LEFT JOIN usuarios u ON u.id = f.usuario_id
        WHERE pd.data = ?
        ORDER BY pd.registrado_em DESC
        """,
        (data,),
    ).fetchall()
    return [dict(r) for r in rows]