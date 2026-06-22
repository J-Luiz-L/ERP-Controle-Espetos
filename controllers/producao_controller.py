"""Controller: lançamento e consulta de produção de espetinhos."""

from database.connection import get_connection, write_lock
from utils.helpers import hoje
from utils.validators import validar_quantidade


def listar_espetos(apenas_ativos=True):
    conn = get_connection()
    sql = "SELECT * FROM espetos"
    if apenas_ativos:
        sql += " WHERE ativo = 1"
    sql += " ORDER BY nome"
    return [dict(r) for r in conn.execute(sql).fetchall()]


def registrar_producao(funcionario_id: int, espeto_id: int, quantidade) -> int:
    """Registra produção e debita a matéria-prima correspondente do estoque,
    de acordo com a receita cadastrada para o espeto (se houver)."""
    quantidade = validar_quantidade(quantidade)

    with write_lock() as conn:
        cur = conn.execute(
            "INSERT INTO producao (funcionario_id, espeto_id, quantidade) VALUES (?,?,?)",
            (funcionario_id, espeto_id, quantidade),
        )
        producao_id = cur.lastrowid

        receita = conn.execute(
            "SELECT materia_prima_id, quantidade_usada FROM espeto_receita WHERE espeto_id = ?",
            (espeto_id,),
        ).fetchall()
        for item in receita:
            conn.execute(
                "UPDATE materias_primas SET estoque_atual = estoque_atual - ? WHERE id = ?",
                (item["quantidade_usada"] * quantidade, item["materia_prima_id"]),
            )

    return producao_id


def producao_do_funcionario(funcionario_id: int, data=None):
    data = data or hoje()
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT pr.id, e.nome AS espeto, pr.quantidade, pr.registrado_em
        FROM producao pr
        JOIN espetos e ON e.id = pr.espeto_id
        WHERE pr.funcionario_id = ? AND pr.data = ?
        ORDER BY pr.registrado_em DESC
        """,
        (funcionario_id, data),
    ).fetchall()
    return [dict(r) for r in rows]


def total_do_funcionario_no_dia(funcionario_id: int, data=None) -> int:
    data = data or hoje()
    conn = get_connection()
    row = conn.execute(
        "SELECT COALESCE(SUM(quantidade),0) AS total FROM producao "
        "WHERE funcionario_id = ? AND data = ?",
        (funcionario_id, data),
    ).fetchone()
    return row["total"]


def producao_total_por_espeto(data_inicio=None, data_fim=None):
    """Produção total (todos os funcionários) agrupada por tipo de espeto."""
    data_inicio = data_inicio or hoje()
    data_fim = data_fim or data_inicio
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT e.id, e.nome AS espeto, COALESCE(SUM(p.quantidade), 0) AS total
        FROM espetos e
        LEFT JOIN producao p
            ON p.espeto_id = e.id AND p.data BETWEEN ? AND ?
        WHERE e.ativo = 1
        GROUP BY e.id
        ORDER BY e.nome
        """,
        (data_inicio, data_fim),
    ).fetchall()
    return [dict(r) for r in rows]


def excluir_producao(producao_id: int, funcionario_id: int = None):
    """Remove um lançamento (e devolve a matéria-prima ao estoque).
    Se funcionario_id for informado, só permite excluir registro do próprio
    funcionário (usado pela tela web do celular)."""
    with write_lock() as conn:
        sql = "SELECT * FROM producao WHERE id = ?"
        params = [producao_id]
        if funcionario_id is not None:
            sql += " AND funcionario_id = ?"
            params.append(funcionario_id)
        registro = conn.execute(sql, params).fetchone()
        if not registro:
            raise ValueError("Registro de produção não encontrado.")

        receita = conn.execute(
            "SELECT materia_prima_id, quantidade_usada FROM espeto_receita WHERE espeto_id = ?",
            (registro["espeto_id"],),
        ).fetchall()
        for item in receita:
            conn.execute(
                "UPDATE materias_primas SET estoque_atual = estoque_atual + ? WHERE id = ?",
                (item["quantidade_usada"] * registro["quantidade"], item["materia_prima_id"]),
            )

        conn.execute("DELETE FROM producao WHERE id = ?", (producao_id,))