"""Paleta de cores do app desktop — mesma identidade visual do app web
(tema "Brasa": carvão escuro + acento laranja-ember)."""

import customtkinter as ctk

CORES = {
    "bg": "#1C1816",
    "surface": "#262120",
    "surface_2": "#2F2926",
    "border": "#3A322E",
    "ember": "#E85D2C",
    "ember_hover": "#F06B3A",
    "ember_deep": "#B23A1E",
    "cream": "#F4ECE3",
    "muted": "#A89A8F",
    "success": "#7A9B57",
    "danger": "#C0392B",
    "warning": "#D4A017",
}


def configurar_aparencia():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("dark-blue")  # base; sobrescrevemos as cores nos widgets


def botao_primario(master, **kwargs):
    padrao = dict(
        fg_color=CORES["ember"],
        hover_color=CORES["ember_hover"],
        text_color=CORES["bg"],
        font=ctk.CTkFont(size=14, weight="bold"),
        corner_radius=10,
        height=38,
    )
    padrao.update(kwargs)
    return ctk.CTkButton(master, **padrao)


def botao_secundario(master, **kwargs):
    padrao = dict(
        fg_color="transparent",
        hover_color=CORES["surface_2"],
        text_color=CORES["cream"],
        border_width=1,
        border_color=CORES["border"],
        font=ctk.CTkFont(size=13),
        corner_radius=10,
        height=34,
    )
    padrao.update(kwargs)
    return ctk.CTkButton(master, **padrao)


def botao_perigo(master, **kwargs):
    padrao = dict(
        fg_color=CORES["danger"],
        hover_color="#9C2E22",
        text_color=CORES["cream"],
        font=ctk.CTkFont(size=13, weight="bold"),
        corner_radius=10,
        height=34,
    )
    padrao.update(kwargs)
    return ctk.CTkButton(master, **padrao)


def titulo(master, texto, tamanho=20, **kwargs):
    padrao = dict(
        text_color=CORES["cream"],
        font=ctk.CTkFont(size=tamanho, weight="bold"),
        anchor="w",
    )
    padrao.update(kwargs)
    return ctk.CTkLabel(master, text=texto, **padrao)


def subtitulo(master, texto, **kwargs):
    padrao = dict(
        text_color=CORES["muted"],
        font=ctk.CTkFont(size=12),
        anchor="w",
    )
    padrao.update(kwargs)
    return ctk.CTkLabel(master, text=texto, **padrao)


def cartao(master, **kwargs):
    padrao = dict(
        fg_color=CORES["surface"],
        corner_radius=14,
        border_width=1,
        border_color=CORES["border"],
    )
    padrao.update(kwargs)
    return ctk.CTkFrame(master, **padrao)