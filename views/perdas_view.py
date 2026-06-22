"""View: registro e listagem de perdas (espetos prontos ou matéria-prima)."""

import customtkinter as ctk

from controllers import perda_controller, producao_controller, estoque_controller
from utils.theme import CORES, titulo, subtitulo, cartao, botao_primario, botao_secundario
from utils.helpers import hoje
from utils.constants import MOTIVOS_PERDA_PADRAO
from utils.validators import ValidationError


class PerdasView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.data_var = ctk.StringVar(value=hoje())
        self.tipo_var = ctk.StringVar(value="espeto")
        self._construir()

    def _construir(self):
        for w in self.winfo_children():
            w.destroy()

        topo = ctk.CTkFrame(self, fg_color="transparent")
        topo.pack(fill="x", padx=4, pady=(4, 12))
        titulo(topo, "Perdas", tamanho=22).pack(side="left")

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

        # ---- Lista de perdas ----
        c_lista = cartao(corpo)
        c_lista.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        titulo(c_lista, f"Perdas — {self.data_var.get()}", tamanho=14).pack(
            anchor="w", padx=16, pady=(14, 6)
        )

        scroll = ctk.CTkScrollableFrame(c_lista, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=10, pady=(0, 8))

        perdas = perda_controller.perdas_do_dia(self.data_var.get())
        if not perdas:
            subtitulo(scroll, "Nenhuma perda nesta data.  🎉").pack(padx=6, pady=12)
        else:
            for p in perdas:
                self._linha_perda(scroll, p)

        # ---- Formulário de nova perda ----
        c_form = cartao(corpo)
        c_form.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        titulo(c_form, "Registrar perda", tamanho=14).pack(anchor="w", padx=16, pady=(14, 8))

        espetos = producao_controller.listar_espetos()
        materias = estoque_controller.listar_materias_primas()
        self._espetos = espetos
        self._materias = materias

        subtitulo(c_form, "O que se perdeu?").pack(anchor="w", padx=16)
        ctk.CTkSegmentedButton(
            c_form, values=["Espeto pronto", "Matéria-prima"],
            variable=self.tipo_var,
            selected_color=CORES["ember"],
            selected_hover_color=CORES["ember_hover"],
            unselected_color=CORES["surface_2"],
            command=lambda v: self._atualizar_seletor(),
        ).pack(fill="x", padx=16, pady=(4, 10))

        subtitulo(c_form, "Item").pack(anchor="w", padx=16)
        self.item_var = ctk.StringVar(value=espetos[0]["nome"] if espetos else "")
        self._seletor = ctk.CTkOptionMenu(
            c_form, variable=self.item_var,
            values=[e["nome"] for e in espetos] or ["—"],
            fg_color=CORES["surface_2"],
            button_color=CORES["ember"],
            button_hover_color=CORES["ember_hover"],
        )
        self._seletor.pack(fill="x", padx=16, pady=(4, 10))

        self.qtd_var = ctk.StringVar(value="1")
        subtitulo(c_form, "Quantidade").pack(anchor="w", padx=16)
        ctk.CTkEntry(
            c_form, textvariable=self.qtd_var,
            fg_color=CORES["surface_2"], border_color=CORES["border"],
        ).pack(fill="x", padx=16, pady=(4, 10))

        self.motivo_var = ctk.StringVar(value=MOTIVOS_PERDA_PADRAO[0])
        subtitulo(c_form, "Motivo").pack(anchor="w", padx=16)
        ctk.CTkOptionMenu(
            c_form, variable=self.motivo_var,
            values=list(MOTIVOS_PERDA_PADRAO),
            fg_color=CORES["surface_2"],
            button_color=CORES["ember"],
            button_hover_color=CORES["ember_hover"],
        ).pack(fill="x", padx=16, pady=(4, 10))

        self.msg_label = ctk.CTkLabel(
            c_form, text="", text_color=CORES["danger"], wraplength=220
        )
        self.msg_label.pack(padx=16)

        botao_primario(c_form, text="Registrar perda", command=self._registrar).pack(
            fill="x", padx=16, pady=(6, 16)
        )

    def _atualizar_seletor(self):
        tipo = self.tipo_var.get()
        if tipo == "Espeto pronto":
            valores = [e["nome"] for e in self._espetos] or ["—"]
            self.item_var.set(valores[0])
        else:
            valores = [m["nome"] for m in self._materias] or ["—"]
            self.item_var.set(valores[0])
        self._seletor.configure(values=valores)

    def _linha_perda(self, master, p):
        frame = ctk.CTkFrame(master, fg_color=CORES["surface_2"], corner_radius=8)
        frame.pack(fill="x", pady=3)

        info = ctk.CTkFrame(frame, fg_color="transparent")
        info.pack(fill="x", padx=10, pady=8)

        nome_item = p["espeto"] or p["materia_prima"]
        unidade = p.get("unidade") or "un."
        ctk.CTkLabel(
            info,
            text=f"{nome_item}  —  {p['quantidade']} {unidade}",
            text_color=CORES["cream"],
            font=ctk.CTkFont(size=13, weight="bold"),
            anchor="w",
        ).pack(anchor="w")

        ctk.CTkLabel(
            info,
            text=f"{p['motivo'] or '-'}  ·  {p['registrado_em']}",
            text_color=CORES["muted"],
            font=ctk.CTkFont(size=11),
            anchor="w",
        ).pack(anchor="w")

    def _registrar(self):
        tipo = self.tipo_var.get()
        espeto_id = None
        materia_prima_id = None

        if tipo == "Espeto pronto":
            espeto = next((e for e in self._espetos if e["nome"] == self.item_var.get()), None)
            if not espeto:
                self.msg_label.configure(text="Selecione um espeto.")
                return
            espeto_id = espeto["id"]
            permitir_decimal = False
        else:
            mp = next((m for m in self._materias if m["nome"] == self.item_var.get()), None)
            if not mp:
                self.msg_label.configure(text="Selecione a matéria-prima.")
                return
            materia_prima_id = mp["id"]
            permitir_decimal = True

        try:
            perda_controller.registrar_perda(
                quantidade=self.qtd_var.get(),
                motivo=self.motivo_var.get(),
                espeto_id=espeto_id,
                materia_prima_id=materia_prima_id,
            )
            self.msg_label.configure(text="")
            self._construir()
        except ValidationError as e:
            self.msg_label.configure(text=str(e))