"""View: painel principal (dashboard) do patrão."""

import socket

import customtkinter as ctk

from controllers import producao_controller, funcionario_controller, estoque_controller
from controllers import pedido_controller, perda_controller
from utils.theme import CORES, titulo, subtitulo, cartao


def _ip_local():
    """Tenta descobrir o IP da máquina na rede local, para mostrar ao patrão
    o endereço que os funcionários devem digitar no celular."""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"


class DashboardView(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app
        self._construir()

    def _construir(self):
        for w in self.winfo_children():
            w.destroy()

        titulo(self, "Painel do Patrão", tamanho=22).pack(anchor="w", padx=4, pady=(4, 0))
        subtitulo(
            self,
            f"Funcionários acessam pelo celular em: http://{_ip_local()}:5000  "
            "(mesma rede Wi-Fi do açougue)",
        ).pack(anchor="w", padx=4, pady=(0, 14))

        linha1 = ctk.CTkFrame(self, fg_color="transparent")
        linha1.pack(fill="x", padx=4, pady=4)

        producao_hoje = producao_controller.producao_total_por_espeto()
        total_hoje = sum(item["total"] for item in producao_hoje)
        pedidos_hoje = pedido_controller.pedidos_do_dia()
        perdas_hoje = perda_controller.perdas_do_dia()

        self._cartao_metrica(linha1, "Produção total hoje", f"{total_hoje} un.", CORES["ember"])
        self._cartao_metrica(linha1, "Pedidos hoje", f"{len(pedidos_hoje)}", CORES["success"])
        self._cartao_metrica(linha1, "Perdas hoje", f"{len(perdas_hoje)}", CORES["danger"])

        corpo = ctk.CTkFrame(self, fg_color="transparent")
        corpo.pack(fill="both", expand=True, padx=4, pady=(14, 4))
        corpo.grid_columnconfigure((0, 1), weight=1)
        corpo.grid_rowconfigure(0, weight=1)

        # ---- Produção por espeto ----
        c1 = cartao(corpo)
        c1.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=4)
        titulo(c1, "Produção por espeto", tamanho=15).pack(anchor="w", padx=16, pady=(14, 8))
        if producao_hoje:
            for item in producao_hoje:
                self._linha(c1, item["espeto"], f"{item['total']} un.")
        else:
            subtitulo(c1, "Nenhuma produção registrada hoje.").pack(padx=16, pady=10)

        # ---- Ranking ----
        c2 = cartao(corpo)
        c2.grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=4)
        titulo(c2, "Ranking de funcionários", tamanho=15).pack(anchor="w", padx=16, pady=(14, 8))
        ranking = funcionario_controller.ranking_funcionarios()
        if ranking:
            for i, item in enumerate(ranking, start=1):
                self._linha(c2, f"{i}º {item['funcionario']}", f"{item['total']} un.")
        else:
            subtitulo(c2, "Nenhum funcionário cadastrado ainda.").pack(padx=16, pady=10)

        corpo2 = ctk.CTkFrame(self, fg_color="transparent")
        corpo2.pack(fill="both", expand=True, padx=4, pady=4)
        corpo2.grid_columnconfigure(0, weight=1)

        c3 = cartao(corpo2)
        c3.grid(row=0, column=0, sticky="nsew", pady=4)
        titulo(c3, "Alertas de estoque (matéria-prima)", tamanho=15).pack(anchor="w", padx=16, pady=(14, 8))
        alertas = estoque_controller.materias_primas_abaixo_do_minimo()
        if alertas:
            for mp in alertas:
                self._linha(c3, mp["nome"], f"{mp['estoque_atual']} {mp['unidade']}", cor_valor=CORES["danger"])
        else:
            subtitulo(c3, "Estoque de matéria-prima em dia. ✅").pack(padx=16, pady=10)

        atualizar = ctk.CTkButton(
            self, text="↻ Atualizar", width=120, height=30, corner_radius=8,
            fg_color=CORES["surface_2"], hover_color=CORES["border"],
            text_color=CORES["cream"], command=self._construir,
        )
        atualizar.pack(anchor="e", padx=4, pady=(10, 0))

    def _cartao_metrica(self, master, rotulo, valor, cor):
        c = cartao(master, width=200, height=84)
        c.pack(side="left", padx=(0, 12), pady=4)
        c.pack_propagate(False)
        ctk.CTkLabel(
            c, text=rotulo, text_color=CORES["muted"], font=ctk.CTkFont(size=12), anchor="w",
        ).pack(anchor="w", padx=16, pady=(14, 0))
        ctk.CTkLabel(
            c, text=valor, text_color=cor, font=ctk.CTkFont(size=24, weight="bold"), anchor="w",
        ).pack(anchor="w", padx=16, pady=(0, 12))

    def _linha(self, master, esquerda, direita, cor_valor=None):
        linha = ctk.CTkFrame(master, fg_color="transparent")
        linha.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(linha, text=esquerda, text_color=CORES["cream"], font=ctk.CTkFont(size=13), anchor="w").pack(side="left")
        ctk.CTkLabel(
            linha, text=direita, text_color=cor_valor or CORES["cream"],
            font=ctk.CTkFont(size=13, weight="bold"), anchor="e",
        ).pack(side="right")