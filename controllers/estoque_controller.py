"""Controller: estoque de espetos (sobras) e de matéria-prima (carne)."""

from database.connection import get_connection, write_lock
from utils.helpers import hoje
from utils.validators import validar_quantidade


def estoque_espetos(data=None):
    """Para cada espeto: produzido - pedido - perdido = sobra (estoque atual)."""
    data = data or hoje()
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT
            e.id, e.nome,
            COALESCE((SELECT SUM(quantidade) FROM producao
                      WHERE espeto_id = e.id AND data = ?), 0) AS produzido,
            COALESCE((SELECT SUM(quantidade) FROM pedidos
                      WHERE espeto_id = e.id AND data = ?), 0) AS pedido,
            COALESCE((SELECT SUM(quantidade) FROM perdas
                      WHERE espeto_id = e.id AND data = ?), 0) AS perdido
        FROM espetos e
        WHERE e.ativo = 1
        ORDER BY e.nome
        """,
        (data, data, data),
    ).fetchall()

    resultado = []
    for r in rows:
        d = dict(r)
        d["sobra"] = d["produzido"] - d["pedido"] - d["perdido"]
        resultado.append(d)
    return resultado


def listar_materias_primas():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM materias_primas ORDER BY nome").fetchall()
    return [dict(r) for r in rows]


def materias_primas_abaixo_do_minimo():
    return [m for m in listar_materias_primas() if m["estoque_atual"] < m["estoque_minimo"]]


def reabastecer_materia_prima(materia_prima_id: int, quantidade):
    """Entrada de estoque (ex: chegou carne nova do fornecedor)."""
    quantidade = validar_quantidade(quantidade, permitir_decimal=True)
    with write_lock() as conn:
        conn.execute(
            "UPDATE materias_primas SET estoque_atual = estoque_atual + ? WHERE id = ?",
            (quantidade, materia_prima_id),
        )


def ajustar_estoque_materia_prima(materia_prima_id: int, novo_valor):
    """Ajuste manual (ex: contagem física de estoque no fechamento)."""
    novo_valor = validar_quantidade(novo_valor, permitir_decimal=True)
    with write_lock() as conn:
        conn.execute(
            "UPDATE materias_primas SET estoque_atual = ? WHERE id = ?",
            (novo_valor, materia_prima_id),
        )


def definir_receita(espeto_id: int, materia_prima_id: int, quantidade_usada):
    """Define quanto de uma matéria-prima é gasto por unidade do espeto."""
    quantidade_usada = validar_quantidade(quantidade_usada, permitir_decimal=True)
    with write_lock() as conn:
        conn.execute(
            """INSERT INTO espeto_receita (espeto_id, materia_prima_id, quantidade_usada)
               VALUES (?,?,?)
               ON CONFLICT(espeto_id, materia_prima_id)
               DO UPDATE SET quantidade_usada = excluded.quantidade_usada""",
            (espeto_id, materia_prima_id, quantidade_usada),
        )


def receita_do_espeto(espeto_id: int):
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT mp.id, mp.nome, mp.unidade, er.quantidade_usada
        FROM espeto_receita er
        JOIN materias_primas mp ON mp.id = er.materia_prima_id
        WHERE er.espeto_id = ?
        ORDER BY mp.nome
        """,
        (espeto_id,),
    ).fetchall()
    return [dict(r) for r in rows]