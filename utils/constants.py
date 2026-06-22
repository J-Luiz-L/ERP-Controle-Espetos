"""Constantes usadas em todo o sistema."""

TIPO_FUNCIONARIO = "funcionario"
TIPO_PATRAO = "patrao"
TIPOS_USUARIO = (TIPO_FUNCIONARIO, TIPO_PATRAO)

UNIDADES_MATERIA_PRIMA = ("kg", "g", "un", "l", "ml")

MOTIVOS_PERDA_PADRAO = (
    "Caiu no chão",
    "Queimou/passou do ponto",
    "Venceu / estragou",
    "Erro de preparo",
    "Devolução de cliente",
    "Outro",
)

# Nome da sessão usada pelo Flask para identificar o usuário logado
SESSION_USER_ID = "usuario_id"
SESSION_USER_TIPO = "usuario_tipo"
SESSION_USER_NOME = "usuario_nome"
SESSION_FUNCIONARIO_ID = "funcionario_id"