"""
schema.py
----------
Define a estrutura (DDL) do banco de dados SQLite e os dados iniciais (seed)
usados na primeira execução do sistema.
"""

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS usuarios (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nome            TEXT NOT NULL,
    login           TEXT NOT NULL UNIQUE,
    senha_hash      TEXT NOT NULL,
    tipo            TEXT NOT NULL CHECK(tipo IN ('funcionario', 'patrao')),
    ativo           INTEGER NOT NULL DEFAULT 1,
    criado_em       TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS funcionarios (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    usuario_id      INTEGER NOT NULL UNIQUE REFERENCES usuarios(id),
    cargo           TEXT,
    ativo           INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS espetos (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nome            TEXT NOT NULL UNIQUE,
    preco_venda     REAL NOT NULL DEFAULT 0,
    ativo           INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS materias_primas (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    nome            TEXT NOT NULL UNIQUE,
    unidade         TEXT NOT NULL DEFAULT 'kg',
    estoque_atual   REAL NOT NULL DEFAULT 0,
    estoque_minimo  REAL NOT NULL DEFAULT 0
);

-- "Receita" de cada espeto: quanto de cada matéria-prima ele consome.
-- Isso permite debitar o estoque de carne automaticamente a cada produção.
CREATE TABLE IF NOT EXISTS espeto_receita (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    espeto_id           INTEGER NOT NULL REFERENCES espetos(id),
    materia_prima_id    INTEGER NOT NULL REFERENCES materias_primas(id),
    quantidade_usada    REAL NOT NULL,
    UNIQUE(espeto_id, materia_prima_id)
);

CREATE TABLE IF NOT EXISTS producao (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    funcionario_id  INTEGER NOT NULL REFERENCES funcionarios(id),
    espeto_id       INTEGER NOT NULL REFERENCES espetos(id),
    quantidade      INTEGER NOT NULL CHECK(quantidade > 0),
    data            TEXT NOT NULL DEFAULT (date('now', 'localtime')),
    registrado_em   TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS pedidos (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    espeto_id       INTEGER NOT NULL REFERENCES espetos(id),
    quantidade      INTEGER NOT NULL CHECK(quantidade > 0),
    cliente         TEXT,
    observacao      TEXT,
    funcionario_id  INTEGER REFERENCES funcionarios(id),
    data            TEXT NOT NULL DEFAULT (date('now', 'localtime')),
    registrado_em   TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE TABLE IF NOT EXISTS perdas (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    espeto_id           INTEGER REFERENCES espetos(id),
    materia_prima_id    INTEGER REFERENCES materias_primas(id),
    quantidade          REAL NOT NULL CHECK(quantidade > 0),
    motivo              TEXT,
    funcionario_id      INTEGER REFERENCES funcionarios(id),
    data                TEXT NOT NULL DEFAULT (date('now', 'localtime')),
    registrado_em       TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    CHECK ( (espeto_id IS NOT NULL) OR (materia_prima_id IS NOT NULL) )
);

CREATE INDEX IF NOT EXISTS idx_producao_data ON producao(data);
CREATE INDEX IF NOT EXISTS idx_pedidos_data ON pedidos(data);
CREATE INDEX IF NOT EXISTS idx_perdas_data ON perdas(data);
"""


def seed_data(conn):
    """Insere dados iniciais apenas se as tabelas estiverem vazias."""
    from werkzeug.security import generate_password_hash

    cur = conn.execute("SELECT COUNT(*) AS n FROM usuarios")
    if cur.fetchone()["n"] == 0:
        # Usuário patrão padrão - TROCAR A SENHA NO PRIMEIRO ACESSO!
        conn.execute(
            "INSERT INTO usuarios (nome, login, senha_hash, tipo) VALUES (?,?,?,?)",
            ("Patrão", "admin", generate_password_hash("admin123"), "patrao"),
        )

    cur = conn.execute("SELECT COUNT(*) AS n FROM espetos")
    if cur.fetchone()["n"] == 0:
        espetos_iniciais = [
            ("Espetinho de Carne", 8.0),
            ("Espetinho de Frango", 7.0),
            ("Espetinho de Linguiça", 7.0),
            ("Espetinho de Coração", 8.0),
            ("Espetinho de Queijo Coalho", 7.0),
            ("Espetinho de Pão de Alho", 6.0),
        ]
        conn.executemany(
            "INSERT INTO espetos (nome, preco_venda) VALUES (?, ?)", espetos_iniciais
        )

    cur = conn.execute("SELECT COUNT(*) AS n FROM materias_primas")
    if cur.fetchone()["n"] == 0:
        materias_iniciais = [
            ("Carne Bovina", "kg", 0, 5),
            ("Frango", "kg", 0, 5),
            ("Linguiça", "kg", 0, 3),
            ("Coração de Frango", "kg", 0, 2),
            ("Queijo Coalho", "kg", 0, 2),
            ("Pão de Alho", "un", 0, 10),
        ]
        conn.executemany(
            "INSERT INTO materias_primas (nome, unidade, estoque_atual, estoque_minimo) "
            "VALUES (?, ?, ?, ?)",
            materias_iniciais,
        )

    conn.commit()