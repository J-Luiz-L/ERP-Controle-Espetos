"""View: pedidos do dia — listagem e cadastro pelo patrão."""

import customtkinter as ctk

from controllers import pedido_controller, producao_controller
from utils.theme import CORES, titulo, subtitulo, cartao, botao_primario, botao_secundario, botao_perigo
from utils.helpers import hoje
from utils.validators import ValidationError


class PedidosView(ctk.CTkFrame):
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
        titulo(topo, "Pedidos", tamanho=22).pack(side="left")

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

        # ---- Lista de pedidos ----
        c_lista = cartao(corpo)
        c_lista.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        titulo(c_lista, f"Pedidos — {self.data_var.get()}", tamanho=14).pack(
            anchor="w", padx=16, pady=(14, 6)
        )

        scroll = ctk.CTkScrollableFrame(c_lista, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=(0, 8))

        pedidos = pedido_controller.pedidos_do_dia(self.data_var.get())
        if not pedidos:
            subtitulo(scroll, "Nenhum pedido nesta data.").pack(padx=6, pady=12)
        else:
            for p in pedidos:
                self._linha_pedido(scroll, p)

        total_pedido = sum(p["quantidade"] for p in pedidos)
        subtitulo(c_lista, f"Total pedido: {total_pedido} unidades").pack(
            anchor="e", padx=16, pady=(0, 10)
        )

        # ---- Formulário de novo pedido ----
        c_form = cartao(corpo)
        c_form.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        titulo(c_form, "Novo pedido", tamanho=14).pack(anchor="w", padx=16, pady=(14, 8))

        espetos = producao_controller.listar_espetos()
        self._espetos = espetos
        self.espeto_var = ctk.StringVar(value=espetos[0]["nome"] if espetos else "")
        self.qtd_var = ctk.StringVar(value="1")
        self.cliente_var = ctk.StringVar()
        self.obs_var = ctk.StringVar()

        for rotulo, var, placeholder in [
            ("Espeto", None, None),
            ("Quantidade", self.qtd_var, "Ex: 20"),
            ("Cliente", self.cliente_var, "Opcional"),
            ("Observação", self.obs_var, "Opcional"),
        ]:
            subtitulo(c_form, rotulo).pack(anchor="w", padx=16)
            if rotulo == "Espeto":
                ctk.CTkOptionMenu(
                    c_form, variable=self.espeto_var,
                    values=[e["nome"] for e in espetos] or ["—"],
                    fg_color=CORES["surface_2"],
                    button_color=CORES["ember"],
                    button_hover_color=CORES["ember_hover"],
                ).pack(fill="x", padx=16, pady=(4, 10))
            else:
                ctk.CTkEntry(
                    c_form, textvariable=var, placeholder_text=placeholder,
                    fg_color=CORES["surface_2"], border_color=CORES["border"],
                ).pack(fill="x", padx=16, pady=(4, 10))

        self.msg_label = ctk.CTkLabel(
            c_form, text="", text_color=CORES["danger"], wraplength=220
        )
        self.msg_label.pack(padx=16)

        botao_primario(c_form, text="Registrar pedido", command=self._registrar).pack(
            fill="x", padx=16, pady=(6, 16)
        )

    def _linha_pedido(self, master, p):
        frame = ctk.CTkFrame(master, fg_color=CORES["surface_2"], corner_radius=8)
        frame.pack(fill="x", pady=3)

        info = ctk.CTkFrame(frame, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True, padx=10, pady=8)

        ctk.CTkLabel(
            info,
            text=f"{p['espeto']}  —  {p['quantidade']} un.",
            text_color=CORES["cream"],
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w",
        ).pack(anchor="w")

        detalhe = f"{p['cliente'] or 'Sem cliente'}  ·  {p['registrado_em']}"
        ctk.CTkLabel(
            info, text=detalhe,
            text_color=CORES["muted"], font=ctk.CTkFont(size=11), anchor="w",
        ).pack(anchor="w")

        botao_perigo(
            frame, text="✕", width=36, height=30,
            command=lambda pid=p["id"]: self._excluir(pid),
        ).pack(side="right", padx=8)

    def _registrar(self):
        espeto = next(
            (e for e in self._espetos if e["nome"] == self.espeto_var.get()), None
        )
        if not espeto:
            self.msg_label.configure(text="Nenhum espeto selecionado.")
            return
        try:
            pedido_controller.registrar_pedido(
                espeto_id=espeto["id"],
                quantidade=self.qtd_var.get(),
                cliente=self.cliente_var.get().strip() or None,
                observacao=self.obs_var.get().strip() or None,
            )
            self.msg_label.configure(text="")
            self._construir()
        except ValidationError as e:
            self.msg_label.configure(text=str(e))

    def _excluir(self, pedido_id):
        pedido_controller.excluir_pedido(pedido_id)
        self._construir()