"""
PalForge - Dashboard: estado do servidor, controles e manutenção.
"""

import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from core.parser_ini import PalworldConfigParser
from core.paths import ASSETS_DIR
from core.process_manager import (
    iniciar_servidor,
    obter_status_processo,
    parar_servidor,
    processo_rodando,
)
from core.rest_api import RestApiError, api_do_ini
from core.server_control import (
    aguardar_parada,
    ativar_desligamento_seguro,
    parar_com_seguranca,
)
from core.steamcmd_manager import (
    desinstalar_servidor,
    instalar_ou_atualizar_servidor,
    validar_pasta_desinstalacao,
    verificar_instalacao,
)
from core.theme import FONT, c
from core.world_backup import criar_backup_mundo, pasta_mundo


ARGUMENTOS_SERVIDOR = [
    "-useperfthreads",
    "-NoAsyncLoadingThread",
    "-UseMultithreadForDS",
]


class OperacaoCancelada(Exception):
    pass


class DashboardPage(ctk.CTkFrame):
    REFRESH_INTERVAL_MS = 5000

    def __init__(self, parent, app):
        super().__init__(parent, fg_color=c("bg"), corner_radius=0)

        self.app = app
        self.is_visible = False
        self.refresh_running = False
        self.refresh_job = None
        self.online = False
        self.seguro = False
        self.card_values = {}

        self.build()

    # =========================================================
    # Interface
    # =========================================================

    def build(self):
        self.hero()
        self.action_bar()
        self.cards()

        lower = ctk.CTkFrame(self, fg_color="transparent")
        lower.pack(fill="both", expand=True, padx=28, pady=(0, 18))
        lower.grid_columnconfigure(0, weight=3)
        lower.grid_columnconfigure(1, weight=2)
        lower.grid_rowconfigure(0, weight=1)

        self.output_panel(lower)
        self.maintenance_panel(lower)

    def hero(self):
        escala = ctk.ScalingTracker.get_window_scaling(self.app)
        opcao = min((100, 125, 150, 200), key=lambda v: abs(v - escala * 100))

        try:
            self.banner = tk.PhotoImage(master=self, file=str(ASSETS_DIR / f"banner_{opcao}.png"))
            altura = self.banner.height()
        except tk.TclError:
            self.banner = None
            altura = int(200 * escala)

        self.canvas = tk.Canvas(self, height=altura, bg=c("bg"), highlightthickness=0, bd=0)
        self.canvas.pack(fill="x")

        if self.banner:
            self.canvas_banner = self.canvas.create_image(0, 0, image=self.banner, anchor="ne")
            self.canvas.bind(
                "<Configure>", lambda e: self.canvas.coords(self.canvas_banner, e.width, 0)
            )

        def texto(y, tamanho, cor, peso="normal", conteudo=""):
            # Tamanho negativo = pixels, para acompanhar a escala do Windows.
            return self.canvas.create_text(
                int(30 * escala), int(y * escala), anchor="w", text=conteudo, fill=c(cor),
                font=(FONT, -int(tamanho * escala), peso),
            )

        texto(48, 13, "cyan", "bold", "SEU SERVIDOR PALWORLD")
        self.hero_name = texto(82, 34, "text", "bold")
        self.hero_status = texto(124, 18, "muted", "bold")
        self.hero_detail = texto(152, 14, "muted")

    def botao(self, parent, texto, comando, estilo="dark", **opcoes):
        cores = {
            "dark": ("button_dark", "button_dark_hover", "text"),
            "gold": ("gold", "gold_hover", "on_gold"),
            "red": ("red_dark", "red_hover", "text"),
        }[estilo]

        return ctk.CTkButton(
            parent, text=texto, command=comando, height=42, corner_radius=10,
            font=(FONT, 14, "bold"), fg_color=c(cores[0]), hover_color=c(cores[1]),
            text_color=c(cores[2]), **opcoes,
        )

    def action_bar(self):
        bar = ctk.CTkFrame(self, fg_color=c("card"), corner_radius=14, border_width=1, border_color=c("border"))
        bar.pack(fill="x", padx=28, pady=(0, 12))

        self.btn_start = self.botao(bar, "▶  Iniciar", self.start_server, "gold", width=130)
        self.btn_start.pack(side="left", padx=(14, 8), pady=12)

        self.btn_restart = self.botao(bar, "Reiniciar", self.restart_server, width=110)
        self.btn_restart.pack(side="left", padx=(0, 8), pady=12)

        self.btn_stop = self.botao(bar, "Parar", self.stop_server, "red", width=100)
        self.btn_stop.pack(side="left", pady=12)

        self.btn_safe = self.botao(bar, "Ativar", self.enable_safe_shutdown, width=80)

        self.safe_label = ctk.CTkLabel(bar, text="", font=(FONT, 13), text_color=c("muted"))
        self.safe_label.pack(side="right", padx=16)

    def cards(self):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack(fill="x", padx=20, pady=(0, 12))

        itens = (
            ("players", "Jogadores"), ("uptime", "Tempo ligado"), ("cpu", "CPU"),
            ("ram", "Memória"), ("fps", "FPS do servidor"), ("days", "Dia no mundo"),
        )

        for coluna, (chave, titulo) in enumerate(itens):
            card = ctk.CTkFrame(frame, fg_color=c("card"), corner_radius=14)
            card.grid(row=0, column=coluna, padx=8, sticky="nsew")
            frame.grid_columnconfigure(coluna, weight=1, uniform="card")

            ctk.CTkLabel(
                card, text=titulo, font=(FONT, 12), text_color=c("muted"), height=18,
            ).pack(anchor="w", padx=16, pady=(12, 0))

            valor = ctk.CTkLabel(card, text="--", font=(FONT, 21, "bold"), text_color=c("text"))
            valor.pack(anchor="w", padx=16, pady=(0, 10))
            self.card_values[chave] = valor

    def painel(self, parent, titulo, coluna, padx):
        painel = ctk.CTkFrame(parent, fg_color=c("card"), corner_radius=14)
        painel.grid(row=0, column=coluna, sticky="nsew", padx=padx)
        ctk.CTkLabel(
            painel, text=titulo, font=(FONT, 16, "bold"), text_color=c("text"),
        ).pack(anchor="w", padx=18, pady=(12, 6))
        return painel

    def output_panel(self, parent):
        painel = self.painel(parent, "Atividade", 0, (0, 8))

        self.output = ctk.CTkTextbox(
            painel, fg_color=c("bg"), text_color=c("text"), corner_radius=10,
            font=("Consolas", 12), wrap="word", height=80, state="disabled",
        )
        self.output.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.log("PalForge pronto.")

    def maintenance_panel(self, parent):
        painel = self.painel(parent, "Manutenção", 1, (8, 0))

        grade = ctk.CTkFrame(painel, fg_color="transparent")
        grade.pack(fill="x", padx=14, pady=(0, 14))
        grade.grid_columnconfigure((0, 1), weight=1, uniform="m")

        botoes = (
            ("Localizar servidor", self.app.localizar_servidor, "dark"),
            ("Instalar servidor", self.install_server, "dark"),
            ("Atualizar / validar", self.update_server, "dark"),
            ("Verificar arquivos", self.check_installation, "dark"),
            ("Backups do mundo", lambda: self.app.show_page("backups"), "dark"),
            ("Desinstalar", self.uninstall_server, "red"),
        )

        for i, (texto, comando, estilo) in enumerate(botoes):
            self.botao(grade, texto, comando, estilo, width=60).grid(
                row=i // 2, column=i % 2, sticky="ew", padx=4, pady=4
            )

    def log(self, message):
        self.output.configure(state="normal")
        self.output.insert("end", str(message) + "\n")
        self.output.see("end")
        self.output.configure(state="disabled")

    def safe_log(self, message):
        self.app.after(0, lambda: self.log(message))

    # =========================================================
    # Estado do servidor
    # =========================================================

    def on_show(self):
        self.is_visible = True
        self.refresh_status()

    def on_hide(self):
        self.is_visible = False

        if self.refresh_job is not None:
            self.after_cancel(self.refresh_job)
            self.refresh_job = None

    def destroy(self):
        self.on_hide()
        super().destroy()

    def refresh_page(self):
        self.refresh_status()

    def refresh_status(self):
        if not self.is_visible or self.refresh_running:
            return

        self.refresh_running = True
        pasta = self.app.server_path
        ini = self.app.ini_path

        def worker():
            status = {"online": False}
            info = {"pasta": pasta, "nome": None, "max": "--", "seguro": False, "metricas": None}

            try:
                status = obter_status_processo()

                if ini:
                    parser = PalworldConfigParser()
                    parser.load(ini)
                    info["nome"] = parser.get("ServerName", "").strip('"')
                    info["max"] = parser.get("ServerPlayerMaxNum", "--")

                api = api_do_ini(ini)
                info["seguro"] = api is not None

                if api and status["online"]:
                    info["metricas"] = api.metricas(timeout=2)
            except (OSError, ValueError, RestApiError):
                pass

            self.app.after(0, lambda: self._apply_status(status, info))

        threading.Thread(target=worker, daemon=True).start()

    def _apply_status(self, status, info):
        self.refresh_running = False

        if not self.winfo_exists() or not self.is_visible:
            return

        self.online = online = status["online"]
        self.seguro = info["seguro"]
        metricas = info["metricas"] or {}
        pasta = info["pasta"]

        nome = info["nome"] or (pasta.name if pasta else "Nenhum servidor carregado")
        if len(nome) > 38:
            nome = nome[:37] + "…"

        if not pasta:
            detalhe = "Localize um servidor existente ou instale um novo em Manutenção."
        elif not self.app.ini_path:
            detalhe = "Falta a configuração inicial: abra a aba Servidor para criar."
        elif online and info["seguro"] and info["metricas"] is None:
            detalhe = "A REST API não respondeu. Reinicie o servidor se ela foi ativada agora."
        else:
            detalhe = str(pasta)

        if len(detalhe) > 75:
            detalhe = "…" + detalhe[-74:]

        self.canvas.itemconfigure(self.hero_name, text=nome)
        self.canvas.itemconfigure(
            self.hero_status,
            text="●  Online" if online else "●  Offline",
            fill=c("green") if online else c("red"),
        )
        self.canvas.itemconfigure(self.hero_detail, text=detalhe)

        jogadores = metricas.get("currentplayernum", "--")
        valores = {
            "players": f"{jogadores} / {metricas.get('maxplayernum', info['max'])}",
            "uptime": status.get("uptime", "--") if online else "--",
            "cpu": status.get("cpu", "--"),
            "ram": status.get("ram", "--"),
            "fps": metricas.get("serverfps", "--"),
            "days": metricas.get("days", "--"),
        }

        for chave, valor in valores.items():
            self.card_values[chave].configure(text=str(valor))

        self.atualizar_botoes()
        self.refresh_job = self.after(self.REFRESH_INTERVAL_MS, self.refresh_status)

    def atualizar_botoes(self):
        ocupado = self.app.operacao is not None

        for botao, ativo, cor in (
            (self.btn_start, not self.online, "gold"),
            (self.btn_restart, self.online, "button_dark"),
            (self.btn_stop, self.online, "red_dark"),
        ):
            ativo = ativo and not ocupado
            botao.configure(
                state="normal" if ativo else "disabled",
                fg_color=c(cor if ativo else "card_alt"),
            )

        if not self.app.ini_path:
            self.safe_label.configure(text="")
            self.btn_safe.pack_forget()
        elif self.seguro:
            self.safe_label.configure(text="✔ Desligamento seguro ativo", text_color=c("green"))
            self.btn_safe.pack_forget()
        else:
            self.safe_label.configure(text="Desligamento seguro desativado", text_color=c("yellow"))
            self.btn_safe.configure(state="disabled" if ocupado else "normal")
            self.btn_safe.pack(side="right", padx=(0, 14), pady=12, before=self.safe_label)

    # =========================================================
    # Operações em segundo plano
    # =========================================================

    def executar(self, nome, tarefa, sucesso):
        """Roda uma operação longa sem travar a janela, uma por vez."""

        if self.app.operacao:
            messagebox.showinfo("Aguarde", f"{self.app.operacao}: ainda não terminou.")
            return

        self.app.operacao = nome
        self.app.set_status(f"{nome}...")
        self.log(f"{nome}...")
        self.atualizar_botoes()

        def finalizar(erro):
            self.app.operacao = None

            if erro is None:
                self.log(sucesso)
                self.app.set_status(sucesso)
            elif isinstance(erro, OperacaoCancelada):
                self.log("Operação cancelada.")
                self.app.set_status("Operação cancelada")
            else:
                mensagem = str(erro) or type(erro).__name__
                self.log(f"ERRO: {mensagem}")
                self.app.set_status(f"{nome}: falhou")
                messagebox.showerror(nome, mensagem)

            self.atualizar_botoes()
            self.refresh_status()

        def worker():
            erro = None
            try:
                tarefa()
            except Exception as falha:
                erro = falha
            self.app.after(0, lambda: finalizar(erro))

        threading.Thread(target=worker, daemon=True).start()

    def perguntar(self, titulo, mensagem):
        """Mostra uma pergunta a partir da thread de trabalho."""

        resposta = []
        pronto = threading.Event()

        def mostrar():
            try:
                resposta.append(messagebox.askyesno(titulo, mensagem, icon="warning"))
            finally:
                pronto.set()

        self.app.after(0, mostrar)
        pronto.wait()
        return bool(resposta and resposta[0])

    def _parar(self, ini):
        """Tenta o desligamento seguro; à força, só com autorização."""

        if not processo_rodando():
            return

        api = api_do_ini(ini)

        if api:
            try:
                parar_com_seguranca(api, self.safe_log)
                return
            except (RestApiError, TimeoutError) as erro:
                motivo = str(erro)
        else:
            motivo = "O desligamento seguro está desativado neste servidor."

        if not processo_rodando():
            return

        if not self.perguntar(
            "Parar à força?",
            f"{motivo}\n\nParar à força pode perder o progresso desde o último "
            "salvamento automático.\n\nParar à força mesmo assim?",
        ):
            raise OperacaoCancelada

        parar_servidor()

        if not aguardar_parada(15):
            raise RuntimeError("O servidor não encerrou. Tente abrir o PalForge como administrador.")

        self.safe_log("Servidor parado à força.")

    def _backup_antes(self, pasta):
        if any(pasta_mundo(pasta).rglob("Level.sav")):
            self.safe_log("Guardando um backup do mundo...")
            self.safe_log(f"Backup: {criar_backup_mundo(pasta, 'antes-de-atualizar').name}")

    # =========================================================
    # Ações
    # =========================================================

    def choose_server_folder(self):
        folder = filedialog.askdirectory(title="Escolha a pasta do servidor Palworld")
        return Path(folder) if folder else None

    def start_server(self):
        folder = self.app.server_path or self.choose_server_folder()

        if folder:
            self.executar(
                "Iniciando servidor",
                lambda: iniciar_servidor(folder, argumentos_extra=ARGUMENTOS_SERVIDOR),
                "Servidor iniciado.",
            )

    def stop_server(self):
        if messagebox.askyesno("Parar servidor", "Deseja parar o servidor agora?"):
            ini = self.app.ini_path
            self.executar("Parando servidor", lambda: self._parar(ini), "Servidor parado.")

    def restart_server(self):
        folder = self.app.server_path or self.choose_server_folder()

        if not folder or not messagebox.askyesno("Reiniciar servidor", "Deseja reiniciar o servidor agora?"):
            return

        ini = self.app.ini_path

        def tarefa():
            self._parar(ini)
            iniciar_servidor(folder, argumentos_extra=ARGUMENTOS_SERVIDOR)

        self.executar("Reiniciando servidor", tarefa, "Servidor reiniciado.")

    def enable_safe_shutdown(self):
        if processo_rodando():
            messagebox.showinfo(
                "Desligamento seguro",
                "Pare o servidor primeiro: a mudança no INI só vale quando ele inicia.",
            )
            return

        if not messagebox.askyesno(
            "Ativar desligamento seguro",
            "O PalForge vai ligar a REST API oficial do Palworld neste servidor. Com ela, "
            "o mundo é salvo e os jogadores são avisados antes de desligar.\n\n"
            "Se não houver senha de administrador, uma será criada.\n\n"
            "Não libere a porta da REST API (8212) no roteador. Ativar?",
        ):
            return

        try:
            criou_senha = ativar_desligamento_seguro(self.app.ini_path)
        except (OSError, ValueError) as erro:
            messagebox.showerror("Desligamento seguro", str(erro))
            return

        self.app.descartar_pagina("server")
        self.seguro = True
        self.atualizar_botoes()
        self.log("Desligamento seguro ativado.")

        if criou_senha:
            messagebox.showinfo(
                "Senha criada",
                "Uma senha de administrador foi criada. Você pode trocá-la em Servidor > Acesso.",
            )

    def install_server(self):
        folder = filedialog.askdirectory(title="Escolha onde instalar o servidor Palworld")

        if folder:
            self._instalar(Path(folder), "Instalando servidor", "Servidor instalado.")

    def update_server(self):
        folder = self.app.server_path or self.choose_server_folder()

        if not folder:
            return

        if processo_rodando() and not messagebox.askyesno(
            "Servidor online",
            "O servidor está online.\n\nDeseja parar, atualizar e iniciar novamente?",
        ):
            return

        self._instalar(Path(folder), "Atualizando servidor", "Servidor atualizado.")

    def _instalar(self, folder, nome, sucesso):
        ini = self.app.ini_path

        def tarefa():
            religar = nome.startswith("Atualizando") and processo_rodando()

            if religar:
                self._parar(ini)

            self._backup_antes(folder)
            instalar_ou_atualizar_servidor(folder, log_callback=self.safe_log)

            self.app.after(
                0, lambda: self.app.carregar_servidor(folder, salvar=True, mostrar_mensagem=False)
            )

            if religar:
                self.safe_log("Iniciando o servidor novamente...")
                iniciar_servidor(folder, argumentos_extra=ARGUMENTOS_SERVIDOR)

        self.executar(nome, tarefa, sucesso)

    def check_installation(self):
        folder = self.app.server_path or self.choose_server_folder()

        if not folder:
            return

        linhas = [
            f"{'✅' if ok else '❌'} {nome}"
            for nome, ok in verificar_instalacao(folder).items()
        ]
        self.log("\n".join(linhas))
        messagebox.showinfo("Verificação", "\n".join(linhas))

    def uninstall_server(self):
        folder = self.app.server_path or self.choose_server_folder()

        if not folder:
            return

        try:
            validar_pasta_desinstalacao(folder)
        except (OSError, ValueError) as erro:
            messagebox.showerror("Não é possível desinstalar", str(erro))
            return

        if not messagebox.askyesno(
            "Desinstalar servidor",
            f"Deseja desinstalar o servidor desta pasta?\n\n{folder}\n\n"
            "O mundo, as configurações (Pal/Saved) e os backups serão mantidos.\n"
            "Os mods instalados serão removidos.",
        ):
            return

        ini = self.app.ini_path

        def tarefa():
            self._parar(ini)
            desinstalar_servidor(folder)

        self.executar("Desinstalando servidor", tarefa, "Servidor desinstalado.")
