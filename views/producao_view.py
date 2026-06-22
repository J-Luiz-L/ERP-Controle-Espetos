"""View: produção total — consulta por data e lançamento manual pelo patrão."""

import customtkinter as ctk

from controllers import producao_controller, funcionario_controller
from utils.theme import CORES, titulo, subtitulo, cartao, botao_primario, botao_secundario
from utils.helpers import hoje
from utils.validators import ValidationError


class ProducaoView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.data_var = ctk.StringVar(value=hoje())
        self._construir()

    def _construir(self):
        for w in self.winfo_children():
            w.destroy()

        topo = ctk.CTkFrame(self, fg_color="transparent")
        topo.pack(fill="x", padx=4, pady=(4, 12))
        titulo(topo, "Produção", tamanho=22).pack(side="left")

        filtro = ctk.CTkFrame(topo, fg_color="transparent")
        filtro.pack(side="right")
        ctk.CTkEntry(
            filtro, textvariable=self.data_var, width=120, height=32,
            fg_color=CORES["surface_2"], border_color=CORES["border"],
            placeholder_text="AAAA-MM-DD",
        ).pack(side="left", padx=6)
        botao_secundario(filtro, text="Buscar", width=80, command=self._construir).pack(side="left")

        corpo = ctk.CTkFrame(self, fg_color="transparent")
        corpo.pack(fill="both", expand=True, padx=4)
        corpo.grid_columnconfigure(0, weight=2)
        corpo.grid_columnconfigure(1, weight=1)
        corpo.grid_rowconfigure(0, weight=1)

        # ----- Lista de lançamentos do dia -----
        c_lista = cartao(corpo)
        c_lista.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        titulo(c_lista, f"Lançamentos — {self.data_var.get()}", tamanho=14).pack(anchor="w", padx=16, pady=(14, 4))

        lista_scroll = ctk.CTkScrollableFrame(c_lista, fg_color="transparent")
        lista_scroll.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        registros = self._listar_registros(self.data_var.get())
        if not registros:
            subtitulo(lista_scroll, "Nenhum lançamento nesta data.").pack(padx=6, pady=10)
        for r in registros:
            self._linha_registro(lista_scroll, r)

        total = sum(r["quantidade"] for r in registros)
        subtitulo(c_lista, f"Total do dia: {total} unidades").pack(anchor="e", padx=16, pady=(0, 12))

        # ----- Lançamento manual -----
        c_form = cartao(corpo)
        c_form.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        titulo(c_form, "Lançar produção manualmente", tamanho=14).pack(anchor="w", padx=16, pady=(14, 10))

        funcionarios = funcionario_controller.listar_funcionarios()
        espetos = producao_controller.listar_espetos()

        self.func_var = ctk.StringVar(value=funcionarios[0]["nome"] if funcionarios else "")
        self.espeto_var = ctk.StringVar(value=espetos[0]["nome"] if espetos else "")
        self.qtd_var = ctk.StringVar(value="1")

        subtitulo(c_form, "Funcionário").pack(anchor="w", padx=16)
        ctk.CTkOptionMenu(
            c_form, variable=self.func_var, values=[f["nome"] for f in funcionarios] or ["—"],
            fg_color=CORES["surface_2"], button_color=CORES["ember"], button_hover_color=CORES["ember_hover"],
        ).pack(fill="x", padx=16, pady=(4, 10))

        subtitulo(c_form, "Espeto").pack(anchor="w", padx=16)
        ctk.CTkOptionMenu(
            c_form, variable=self.espeto_var, values=[e["nome"] for e in espetos] or ["—"],
            fg_color=CORES["surface_2"], button_color=CORES["ember"], button_hover_color=CORES["ember_hover"],
        ).pack(fill="x", padx=16, pady=(4, 10))

        subtitulo(c_form, "Quantidade").pack(anchor="w", padx=16)
        ctk.CTkEntry(
            c_form, textvariable=self.qtd_var, fg_color=CORES["surface_2"], border_color=CORES["border"],
        ).pack(fill="x", padx=16, pady=(4, 10))

        self.msg_label = ctk.CTkLabel(c_form, text="", text_color=CORES["danger"], wraplength=220)
        self.msg_label.pack(padx=16)

        botao_primario(c_form, text="Registrar produção", command=self._registrar).pack(
            fill="x", padx=16, pady=(6, 16)
        )

        self._funcionarios = funcionarios
        self._espetos = espetos

    def _listar_registros(self, data):
        from database.connection import get_connection
        conn = get_connection()
        rows = conn.execute(
            """
            SELECT pr.id, u.nome AS funcionario, e.nome AS espeto, pr.quantidade, pr.registrado_em
            FROM producao pr
            JOIN funcionarios f ON f.id = pr.funcionario_id
            JOIN usuarios u ON u.id = f.usuario_id
            JOIN espetos e ON e.id = pr.espeto_id
            WHERE pr.data = ?
            ORDER BY pr.registrado_em DESC
            """,
            (data,),
        ).fetchall()
        return [dict(r) for r in rows]

    def _linha_registro(self, master, r):
        linha = ctk.CTkFrame(master, fg_color=CORES["surface_2"], corner_radius=8)
        linha.pack(fill="x", pady=3)
        texto = f"{r['funcionario']} · {r['espeto']}  —  {r['quantidade']} un."
        ctk.CTkLabel(linha, text=texto, text_color=CORES["cream"], font=ctk.CTkFont(size=12), anchor="w").pack(
            side="left", padx=10, pady=8
        )
        ctk.CTkLabel(linha, text=r["registrado_em"][-8:], text_color=CORES["muted"], font=ctk.CTkFont(size=11)).pack(
            side="right", padx=10
        )

    def _registrar(self):
        func = next((f for f in self._funcionarios if f["nome"] == self.func_var.get()), None)
        espeto = next((e for e in self._espetos if e["nome"] == self.espeto_var.get()), None)
        if not func or not espeto:
            self.msg_label.configure(text="Cadastre funcionários e espetos primeiro.")
            return
        try:
            producao_controller.registrar_producao(func["id"], espeto["id"], self.qtd_var.get())
            self.msg_label.configure(text="")
            self._construir()
        except ValidationError as e:
            self.msg_label.configure(text=str(e))