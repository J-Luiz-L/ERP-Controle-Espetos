"""View: geração de relatórios em Excel e PDF."""

import subprocess
import sys
from pathlib import Path

import customtkinter as ctk

from controllers import relatorio_controller
from utils.theme import CORES, titulo, subtitulo, cartao, botao_primario, botao_secundario
from utils.helpers import hoje


def _abrir_arquivo(caminho: str):
    """Abre o arquivo gerado no visualizador padrão do sistema operacional."""
    try:
        if sys.platform == "win32":
            import os
            os.startfile(caminho)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", caminho])
        else:
            subprocess.Popen(["xdg-open", caminho])
    except Exception:
        pass


class RelatoriosView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self.data_inicio_var = ctk.StringVar(value=hoje())
        self.data_fim_var = ctk.StringVar(value=hoje())
        self._construir()

    def _construir(self):
        for w in self.winfo_children():
            w.destroy()

        titulo(self, "Relatórios", tamanho=22).pack(anchor="w", padx=4, pady=(4, 4))
        subtitulo(
            self, "Os relatórios são salvos em reports/excel/ e reports/pdf/ dentro da pasta do projeto."
        ).pack(anchor="w", padx=4, pady=(0, 16))

        corpo = ctk.CTkFrame(self, fg_color="transparent")
        corpo.pack(fill="both", expand=True, padx=4)
        corpo.grid_columnconfigure(0, weight=1)
        corpo.grid_columnconfigure(1, weight=1)
        corpo.grid_rowconfigure(1, weight=1)

        # ---- Seleção de período ----
        c_periodo = cartao(corpo)
        c_periodo.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 14))
        titulo(c_periodo, "Período do relatório", tamanho=14).pack(anchor="w", padx=16, pady=(14, 8))

        linha = ctk.CTkFrame(c_periodo, fg_color="transparent")
        linha.pack(fill="x", padx=16, pady=(0, 14))

        for rotulo, var in [("De:", self.data_inicio_var), ("Até:", self.data_fim_var)]:
            ctk.CTkLabel(
                linha, text=rotulo,
                text_color=CORES["muted"], font=ctk.CTkFont(size=13),
            ).pack(side="left", padx=(0, 4))
            ctk.CTkEntry(
                linha, textvariable=var, width=130, height=34,
                fg_color=CORES["surface_2"], border_color=CORES["border"],
                placeholder_text="AAAA-MM-DD",
            ).pack(side="left", padx=(0, 18))

        # ---- Card Excel ----
        c_excel = cartao(corpo)
        c_excel.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        ctk.CTkLabel(
            c_excel, text="📊", font=ctk.CTkFont(size=36)
        ).pack(pady=(28, 8))
        titulo(c_excel, "Relatório Excel (.xlsx)", tamanho=15, anchor="center").pack()
        subtitulo(
            c_excel,
            "Gera planilha com 6 abas:\n"
            "Produção · Ranking · Estoque\n"
            "Matéria-prima · Pedidos · Perdas",
            anchor="center",
        ).pack(pady=(6, 20))

        self.msg_excel = ctk.CTkLabel(c_excel, text="", text_color=CORES["success"], wraplength=260)
        self.msg_excel.pack()

        botao_primario(
            c_excel, text="Gerar Excel",
            command=lambda: self._gerar("excel"),
        ).pack(padx=24, pady=(8, 28))

        # ---- Card PDF ----
        c_pdf = cartao(corpo)
        c_pdf.grid(row=1, column=1, sticky="nsew", padx=(8, 0))
        ctk.CTkLabel(
            c_pdf, text="📄", font=ctk.CTkFont(size=36)
        ).pack(pady=(28, 8))
        titulo(c_pdf, "Relatório PDF", tamanho=15, anchor="center").pack()
        subtitulo(
            c_pdf,
            "Gera PDF compacto com:\n"
            "Produção · Ranking de\nfuncionários · Estoque",
            anchor="center",
        ).pack(pady=(6, 20))

        self.msg_pdf = ctk.CTkLabel(c_pdf, text="", text_color=CORES["success"], wraplength=260)
        self.msg_pdf.pack()

        botao_primario(
            c_pdf, text="Gerar PDF",
            command=lambda: self._gerar("pdf"),
        ).pack(padx=24, pady=(8, 28))

    def _gerar(self, tipo: str):
        inicio = self.data_inicio_var.get().strip()
        fim = self.data_fim_var.get().strip()

        msg_label = self.msg_excel if tipo == "excel" else self.msg_pdf
        msg_label.configure(text="Gerando…", text_color=CORES["muted"])
        self.update()

        try:
            if tipo == "excel":
                caminho = relatorio_controller.gerar_relatorio_excel(inicio, fim)
            else:
                caminho = relatorio_controller.gerar_relatorio_pdf(inicio, fim)

            nome = Path(caminho).name
            msg_label.configure(
                text=f"✓ Salvo como:\n{nome}",
                text_color=CORES["success"],
            )
            _abrir_arquivo(caminho)
        except Exception as e:
            msg_label.configure(
                text=f"Erro ao gerar: {e}",
                text_color=CORES["danger"],
            )