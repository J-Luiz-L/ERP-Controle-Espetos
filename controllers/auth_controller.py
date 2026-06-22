"""Controller: autenticação e cadastro de usuários/funcionários."""

from werkzeug.security import generate_password_hash, check_password_hash

from database.connection import get_connection, write_lock
from utils.validators import validar_login_senha, validar_texto_obrigatorio
from utils.constants import TIPOS_USUARIO


def autenticar(login: str, senha: str):
    """Retorna um dict com os dados do usuário (+ funcionario_id, se houver)
    em caso de sucesso, ou None se login/senha inválidos."""
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM usuarios WHERE login = ? AND ativo = 1", (login,)
    ).fetchone()

    if not row or not check_password_hash(row["senha_hash"], senha):
        return None

    usuario = dict(row)
    if usuario["tipo"] == "funcionario":
        func = conn.execute(
            "SELECT id FROM funcionarios WHERE usuario_id = ?", (usuario["id"],)
        ).fetchone()
        usuario["funcionario_id"] = func["id"] if func else None
    else:
        usuario["funcionario_id"] = None

    return usuario


def criar_usuario(nome, login, senha, tipo, cargo=None):
    nome = validar_texto_obrigatorio(nome, "Nome")
    login, senha = validar_login_senha(login, senha)
    if tipo not in TIPOS_USUARIO:
        raise ValueError("Tipo de usuário inválido.")

    senha_hash = generate_password_hash(senha)
    with write_lock() as conn:
        existente = conn.execute(
            "SELECT id FROM usuarios WHERE login = ?", (login,)
        ).fetchone()
        if existente:
            raise ValueError(f"Já existe um usuário com o login '{login}'.")

        cur = conn.execute(
            "INSERT INTO usuarios (nome, login, senha_hash, tipo) VALUES (?,?,?,?)",
            (nome, login, senha_hash, tipo),
        )
        usuario_id = cur.lastrowid

        if tipo == "funcionario":
            conn.execute(
                "INSERT INTO funcionarios (usuario_id, cargo) VALUES (?,?)",
                (usuario_id, cargo),
            )
    return usuario_id


def alterar_senha(usuario_id: int, nova_senha: str):
    if not nova_senha or len(nova_senha) < 4:
        raise ValueError("Senha deve ter pelo menos 4 caracteres.")
    senha_hash = generate_password_hash(nova_senha)
    with write_lock() as conn:
        conn.execute(
            "UPDATE usuarios SET senha_hash = ? WHERE id = ?", (senha_hash, usuario_id)
        )