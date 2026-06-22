"""View: tela de login do app desktop (uso do patrão)."""

import customtkinter as ctk

from controllers import auth_controller
from utils.theme import CORES, titulo, subtitulo, botao_primario


class LoginView(ctk.CTkFrame):
    def __init__(self, master, on_sucesso):
        super().__init__(master, fg_color=CORES["bg"])
        self.on_sucesso = on_sucesso

        wrapper = ctk.CTkFrame(self, fg_color="transparent")
        wrapper.place(relx=0.5, rely=0.5, anchor="center")

        cartao = ctk.CTkFrame(
            wrapper, fg_color=CORES["surface"], corner_radius=18,
            border_width=1, border_color=CORES["border"], width=360,
        )
        cartao.pack()
        cartao.pack_propagate(False)
        cartao.configure(height=340)

        icone = ctk.CTkLabel(
            cartao, text="🍢", font=ctk.CTkFont(size=34),
            fg_color=CORES["ember"], corner_radius=14, width=56, height=56,
        )
        icone.pack(pady=(28, 10))

        titulo(cartao, "CONTROLE DE\nESPETINHOS", tamanho=18, justify="center", anchor="center").pack()
        subtitulo(cartao, "Painel do patrão", anchor="center").pack(pady=(2, 18))

        self.login_var = ctk.StringVar()
        self.senha_var = ctk.StringVar()

        ctk.CTkEntry(
            cartao, textvariable=self.login_var, placeholder_text="Usuário",
            width=280, height=38, corner_radius=10,
            fg_color=CORES["surface_2"], border_color=CORES["border"],
        ).pack(pady=6)

        senha_entry = ctk.CTkEntry(
            cartao, textvariable=self.senha_var, placeholder_text="Senha", show="•",
            width=280, height=38, corner_radius=10,
            fg_color=CORES["surface_2"], border_color=CORES["border"],
        )
        senha_entry.pack(pady=6)
        senha_entry.bind("<Return>", lambda e: self.tentar_login())

        self.erro_label = ctk.CTkLabel(cartao, text="", text_color=CORES["danger"], font=ctk.CTkFont(size=12))
        self.erro_label.pack(pady=(4, 4))

        botao_primario(cartao, text="Entrar", width=280, command=self.tentar_login).pack(pady=(8, 0))

    def tentar_login(self):
        usuario = auth_controller.autenticar(self.login_var.get().strip(), self.senha_var.get())
        if not usuario:
            self.erro_label.configure(text="Usuário ou senha inválidos.")
            return
        if usuario["tipo"] != "patrao":
            self.erro_label.configure(text="Este app é exclusivo para o patrão.\nFuncionários usam o app pelo celular.")
            return
        self.erro_label.configure(text="")
        self.on_sucesso(usuario)