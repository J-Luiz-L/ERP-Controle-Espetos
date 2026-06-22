"""Funções de validação reutilizadas pelos controllers e pelas views."""


class ValidationError(Exception):
    """Erro de validação amigável, pensado para ser exibido ao usuário."""


def validar_quantidade(valor, permitir_decimal=False) -> float:
    """Garante que a quantidade é um número positivo."""
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        raise ValidationError("Quantidade inválida. Digite um número.")

    if numero <= 0:
        raise ValidationError("Quantidade deve ser maior que zero.")

    if not permitir_decimal and not float(numero).is_integer():
        raise ValidationError("Quantidade deve ser um número inteiro (unidades de espeto).")

    return numero


def validar_texto_obrigatorio(valor, campo="Campo") -> str:
    if valor is None or not str(valor).strip():
        raise ValidationError(f"{campo} é obrigatório.")
    return str(valor).strip()


def validar_login_senha(login, senha):
    login = validar_texto_obrigatorio(login, "Login")
    if not senha or len(senha) < 4:
        raise ValidationError("Senha deve ter pelo menos 4 caracteres.")
    return login, senha