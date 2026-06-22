"""View: estoque de espetos (sobras do dia) e matéria-prima."""

import customtkinter as ctk

from controllers import estoque_controller
from utils.theme import CORES, titulo, subtitulo, cartao, botao_primario, botao_secundario
from utils.helpers import hoje
from utils.validators import ValidationError


class EstoqueView(ctk.CTkFrame):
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
        titulo(topo, "Estoque", tamanho=22).pack(side="left")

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
        corpo.grid_columnconfigure(0, weight=1)
        corpo.grid_columnconfigure(1, weight=1)
        corpo.grid_rowconfigure(0, weight=1)

        # ---- Estoque de espetos (sobras) ----
        c_esp = cartao(corpo)
        c_esp.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        titulo(c_esp, "Sobras do dia por espeto", tamanho=14).pack(
            anchor="w", padx=16, pady=(14, 4)
        )
        subtitulo(c_esp, "Produzido − Pedido − Perdido = Sobra").pack(
            anchor="w", padx=16, pady=(0, 8)
        )

        scroll_esp = ctk.CTkScrollableFrame(c_esp, fg_color="transparent")
        scroll_esp.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        for item in estoque_controller.estoque_espetos(self.data_var.get()):
            sobra = item["sobra"]
            cor = CORES["success"] if sobra > 0 else (CORES["warning"] if sobra == 0 else CORES["danger"])
            linha = ctk.CTkFrame(scroll_esp, fg_color=CORES["surface_2"], corner_radius=8)
            linha.pack(fill="x", pady=3)

            ctk.CTkLabel(
                linha, text=item["nome"],
                text_color=CORES["cream"], font=ctk.CTkFont(size=13, weight="bold"), anchor="w",
            ).pack(side="left", padx=12, pady=8)

            detalhe = ctk.CTkFrame(linha, fg_color="transparent")
            detalhe.pack(side="right", padx=12, pady=8)
            ctk.CTkLabel(
                detalhe, text=f"P:{item['produzido']}  R:{item['pedido']}  X:{item['perdido']}",
                text_color=CORES["muted"], font=ctk.CTkFont(size=11),
            ).pack(anchor="e")
            ctk.CTkLabel(
                detalhe, text=f"{sobra} un.",
                text_color=cor, font=ctk.CTkFont(size=14, weight="bold"),
            ).pack(anchor="e")

        # ---- Matéria-prima ----
        c_mp = cartao(corpo)
        c_mp.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        titulo(c_mp, "Matéria-prima", tamanho=14).pack(anchor="w", padx=16, pady=(14, 4))
        subtitulo(c_mp, "Clique em uma item para reabastecer ou ajustar o estoque").pack(
            anchor="w", padx=16, pady=(0, 8)
        )

        scroll_mp = ctk.CTkScrollableFrame(c_mp, fg_color="transparent")
        scroll_mp.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        for mp in estoque_controller.listar_materias_primas():
            abaixo = mp["estoque_atual"] < mp["estoque_minimo"]
            cor = CORES["danger"] if abaixo else CORES["success"]

            btn = ctk.CTkButton(
                scroll_mp,
                text=f"{mp['nome']}    {mp['estoque_atual']} {mp['unidade']}  {'⚠' if abaixo else '✓'}",
                fg_color=CORES["surface_2"],
                hover_color=CORES["border"],
                text_color=cor,
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w",
                corner_radius=8,
                height=42,
                command=lambda m=mp: self._abrir_modal_mp(m),
            )
            btn.pack(fill="x", pady=3)

    def _abrir_modal_mp(self, mp):
        """Abre um popup para reabastecer ou ajustar o estoque da matéria-prima."""
        modal = ctk.CTkToplevel(self)
        modal.title(f"Estoque — {mp['nome']}")
        modal.geometry("340x310")
        modal.resizable(False, False)
        modal.grab_set()
        modal.configure(fg_color=CORES["bg"])

        titulo(modal, mp["nome"], tamanho=16).pack(anchor="w", padx=20, pady=(20, 2))
        subtitulo(
            modal,
            f"Atual: {mp['estoque_atual']} {mp['unidade']}  |  Mínimo: {mp['estoque_minimo']} {mp['unidade']}",
        ).pack(anchor="w", padx=20, pady=(0, 18))

        qtd_var = ctk.StringVar(value="0")
        msg_label = ctk.CTkLabel(modal, text="", text_color=CORES["danger"], wraplength=300)

        frame_entrada = ctk.CTkFrame(modal, fg_color=CORES["surface"], corner_radius=10)
        frame_entrada.pack(fill="x", padx=20)

        subtitulo(frame_entrada, "Quantidade a adicionar (entrada de estoque)").pack(
            anchor="w", padx=14, pady=(12, 4)
        )
        ctk.CTkEntry(
            frame_entrada, textvariable=qtd_var,
            fg_color=CORES["surface_2"], border_color=CORES["border"],
            height=36,
        ).pack(fill="x", padx=14, pady=(0, 12))

        def reabastecer():
            try:
                estoque_controller.reabastecer_materia_prima(mp["id"], qtd_var.get())
                msg_label.configure(text="✓ Estoque atualizado.", text_color=CORES["success"])
                modal.after(800, lambda: (modal.destroy(), self._construir()))
            except ValidationError as e:
                msg_label.configure(text=str(e), text_color=CORES["danger"])

        def ajustar():
            try:
                estoque_controller.ajustar_estoque_materia_prima(mp["id"], qtd_var.get())
                msg_label.configure(text="✓ Estoque ajustado.", text_color=CORES["success"])
                modal.after(800, lambda: (modal.destroy(), self._construir()))
            except ValidationError as e:
                msg_label.configure(text=str(e), text_color=CORES["danger"])

        botoes = ctk.CTkFrame(modal, fg_color="transparent")
        botoes.pack(fill="x", padx=20, pady=12)
        botao_primario(botoes, text="Adicionar ao estoque", command=reabastecer).pack(
            side="left", expand=True, padx=(0, 6)
        )
        botao_secundario(botoes, text="Definir valor exato", command=ajustar).pack(
            side="left", expand=True, padx=(6, 0)
        )

        msg_label.pack(padx=20)