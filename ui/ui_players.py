"""
PalForge - jogadores online, mensagens, expulsões e banimentos.
"""

import threading
from tkinter import messagebox

import customtkinter as ctk

from core.bans import listar_banidos, registrar_ban, remover_ban
from core.process_manager import processo_rodando
from core.rest_api import RestApiError, api_do_ini
from core.theme import FONT, c
from ui.tabela import criar_tabela


class PlayersPage(ctk.CTkFrame):
    REFRESH_INTERVAL_MS = 5000

    def __init__(self, parent, app):
        super().__init__(parent, fg_color=c("bg"), corner_radius=0)

        self.app = app
        self.is_visible = False
        self.lendo = False
        self.enviando = False
        self.refresh_job = None
        self.linhas = {}

        self.build()

    def build(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(22, 10))
        ctk.CTkLabel(
            header, text="👥 Jogadores", font=(FONT, 30, "bold"), text_color=c("text"),
        ).pack(anchor="w")
        self.info = ctk.CTkLabel(header, text="Carregando...", font=(FONT, 14), text_color=c("muted"))
        self.info.pack(anchor="w", pady=(4, 0))

        bar = ctk.CTkFrame(self, fg_color=c("card"), corner_radius=14)
        bar.pack(fill="x", padx=28, pady=(0, 12))
        self.btn_enviar = ctk.CTkButton(
            bar, text="Enviar a todos", width=140, height=40, font=(FONT, 13, "bold"),
            fg_color=c("gold"), hover_color=c("gold_hover"), text_color=c("on_gold"),
            command=self.enviar_mensagem,
        )
        self.btn_enviar.pack(side="right", padx=14, pady=12)
        self.mensagem = ctk.CTkEntry(bar, placeholder_text="Mensagem para todos os jogadores...", height=40)
        self.mensagem.pack(side="left", fill="x", expand=True, padx=(14, 0), pady=12)
        self.mensagem.bind("<Return>", lambda _e: self.enviar_mensagem())

        card = ctk.CTkFrame(self, fg_color=c("card"), corner_radius=14)
        card.pack(fill="both", expand=True, padx=28, pady=(0, 18))

        botoes = ctk.CTkFrame(card, fg_color="transparent")
        botoes.pack(side="bottom", fill="x", padx=12, pady=(0, 12))

        for texto, acao, cor, sobre in (
            ("Banir", self.banir, "red_dark", "red_hover"),
            ("Expulsar", self.expulsar, "button_dark", "button_dark_hover"),
            ("Desbanir", self.desbanir, "button_dark", "button_dark_hover"),
        ):
            ctk.CTkButton(
                botoes, text=texto, width=120, height=38, fg_color=c(cor),
                hover_color=c(sobre), command=acao,
            ).pack(side="right", padx=(8, 0))

        area = ctk.CTkFrame(card, fg_color="transparent")
        area.pack(fill="both", expand=True, padx=12, pady=12)
        area.grid_rowconfigure(0, weight=1)
        area.grid_columnconfigure(0, weight=1)

        self.tabela = criar_tabela(area, (
            ("nome", "Jogador", 280, "w", True),
            ("status", "Status", 110, "w", False),
            ("nivel", "Nível", 80, "w", False),
            ("ping", "Ping", 90, "w", False),
            ("id", "ID", 280, "w", True),
        ))
        self.tabela.tag_configure("online", foreground=c("green"))
        self.tabela.tag_configure("banido", foreground=c("red"))

    # ---------------- Atualização ----------------

    def on_show(self):
        self.is_visible = True
        self.atualizar()

    def on_hide(self):
        self.is_visible = False
        if self.refresh_job is not None:
            self.after_cancel(self.refresh_job)
            self.refresh_job = None

    def destroy(self):
        self.on_hide()
        super().destroy()

    def atualizar(self):
        if self.lendo or not self.is_visible:
            return

        if self.refresh_job is not None:
            self.after_cancel(self.refresh_job)
            self.refresh_job = None

        self.lendo = True
        servidor, ini = self.app.server_path, self.app.ini_path

        def trabalho():
            jogadores = []
            try:
                if not servidor:
                    info = "Nenhum servidor carregado."
                elif api_do_ini(ini) is None:
                    info = "Ative o desligamento seguro no Dashboard para usar esta tela."
                elif not processo_rodando():
                    info = "O servidor está desligado."
                else:
                    jogadores = api_do_ini(ini).jogadores()
                    info = f"{len(jogadores)} jogador(es) online."
            except (RestApiError, OSError) as erro:
                info = str(erro)

            self.app.after(0, lambda: self.mostrar(servidor, jogadores, info))

        threading.Thread(target=trabalho, daemon=True).start()

    def mostrar(self, servidor, jogadores, info):
        self.lendo = False

        if not self.winfo_exists() or not self.is_visible:
            return

        self.info.configure(text=info)
        banidos = listar_banidos(servidor) if servidor else {}
        novas = {}

        for jogador in jogadores:
            userid = str(jogador.get("userId") or "")
            if userid:
                nome = str(jogador.get("name") or "Entrando...")
                ping = jogador.get("ping")
                novas[userid] = (
                    nome, "Online", jogador.get("level", "--"),
                    f"{ping:.0f} ms" if isinstance(ping, (int, float)) else "--", userid,
                )

        for userid, nome in banidos.items():
            novas.setdefault(userid, (nome, "Banido", "--", "--", userid))

        for userid in self.linhas.keys() - novas.keys():
            self.tabela.delete(userid)

        for userid, valores in novas.items():
            tag = "online" if valores[1] == "Online" else "banido"
            if userid not in self.linhas:
                self.tabela.insert("", "end", iid=userid, values=valores, tags=(tag,))
            elif self.linhas[userid] != valores:
                self.tabela.item(userid, values=valores, tags=(tag,))

        self.linhas = novas
        self.refresh_job = self.after(self.REFRESH_INTERVAL_MS, self.atualizar)

    # ---------------- Ações ----------------

    def executar(self, acao, sucesso, ao_concluir=lambda: None):
        api = api_do_ini(self.app.ini_path)

        if api is None:
            messagebox.showinfo("Jogadores", "Ative o desligamento seguro no Dashboard primeiro.")
            return

        if self.enviando:
            return

        self.enviando = True

        def finalizar(erro):
            self.enviando = False
            if erro:
                messagebox.showerror("Jogadores", str(erro))
                return
            ao_concluir()
            self.app.set_status(sucesso)
            self.app.registrar_atividade(sucesso)
            if self.winfo_exists():
                self.atualizar()

        def trabalho():
            falha = None
            try:
                acao(api)
            except Exception as erro:
                falha = erro
            self.app.after(0, lambda: finalizar(falha))

        threading.Thread(target=trabalho, daemon=True).start()

    def enviar_mensagem(self):
        texto = self.mensagem.get().strip()

        if texto:
            self.executar(
                lambda api: api.anunciar(texto), "Mensagem enviada aos jogadores",
                lambda: self.winfo_exists() and self.mensagem.delete(0, "end"),
            )

    def selecionado(self, status):
        """Retorna (id, nome) da linha selecionada, se ela tiver este status."""

        selecao = self.tabela.selection()
        linha = self.linhas.get(selecao[0]) if selecao else None

        if not linha or linha[1] != status:
            messagebox.showinfo("Jogadores", f"Selecione na lista um jogador com status {status}.")
            return None

        return selecao[0], linha[0]

    def expulsar(self):
        alvo = self.selecionado("Online")

        if alvo and messagebox.askyesno("Expulsar", f"Expulsar {alvo[1]}?\n\nEle poderá entrar de novo."):
            self.executar(
                lambda api: api.expulsar(alvo[0], "Você foi expulso do servidor."),
                f"{alvo[1]} foi expulso",
            )

    def banir(self):
        alvo = self.selecionado("Online")
        servidor = self.app.server_path

        if alvo and messagebox.askyesno(
            "Banir", f"Banir {alvo[1]}?\n\nEle não poderá mais entrar até ser desbanido.", icon="warning"
        ):
            self.executar(
                lambda api: api.banir(alvo[0], "Você foi banido do servidor."),
                f"{alvo[1]} foi banido",
                lambda: registrar_ban(servidor, *alvo),
            )

    def desbanir(self):
        alvo = self.selecionado("Banido")
        servidor = self.app.server_path

        if alvo:
            self.executar(
                lambda api: api.desbanir(alvo[0]), f"{alvo[1]} foi desbanido",
                lambda: remover_ban(servidor, alvo[0]),
            )
