"""Funções utilitárias diversas (datas, formatação, etc.)."""

from datetime import date, datetime


def hoje() -> str:
    """Data de hoje no formato usado pelo banco (YYYY-MM-DD)."""
    return date.today().isoformat()


def formatar_data_br(data_iso: str) -> str:
    """Converte 'YYYY-MM-DD' para 'DD/MM/YYYY'."""
    try:
        return datetime.strptime(data_iso, "%Y-%m-%d").strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        return data_iso or ""


def formatar_numero(valor, casas=0) -> str:
    """Formata número no padrão brasileiro (1.234,5)."""
    try:
        texto = f"{float(valor):,.{casas}f}"
        return texto.replace(",", "X").replace(".", ",").replace("X", ".")
    except (TypeError, ValueError):
        return str(valor)


def formatar_moeda(valor) -> str:
    return f"R$ {formatar_numero(valor, 2)}"