"""
=============================================
PalForge
Palworld Server Manager

Arquivo: ui_dashboard.py
Versão: 1.1.3
Autor: Bleidex Games & OpenAI
=============================================
"""

from pathlib import Path
from tkinter import filedialog, messagebox
import threading

import customtkinter as ctk
from core.theme import c

from core.steamcmd_manager import instalar_ou_atualizar_servidor, verificar_instalacao, desinstalar_servidor, validar_pasta_desinstalacao
from core.process_manager import (
    processo_rodando,
    iniciar_servidor,
    parar_servidor,
    reiniciar_servidor,
    obter_status_processo,
)


class DashboardPage(ctk.CTkFrame):
    REFRESH_INTERVAL_MS = 5000

    def __init__(self, parent, app):
        super().__init__(parent, fg_color=c("bg"), corner_radius=0)

        self.app = app
        self.auto_refresh_enabled = False
        self.is_visible = False
        self.refresh_running = False
        self.refresh_job = None
        self.last_values = {}

        self.pack(fill="both", expand=True)
        self.build()

    def build(self):
        self.header()
        self.cards()
        self.monitor_cards()
        self.control_center()
        self.output_panel()

    def header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(22, 10))

        title = ctk.CTkLabel(
            header,
            text="⚒ Dashboard",
            font=("Arial", 32, "bold"),
            text_color=c("text"),
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header,
            text="Centro de controle do seu servidor Palworld.",
            font=("Arial", 14),
            text_color=c("muted"),
        )
        subtitle.pack(anchor="w", pady=(4, 0))

    def cards(self):
        self.cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_frame.pack(fill="x", padx=28, pady=(0, 12))

        self.card_values = {}

        self.info_card("Servidor", "Não carregado", "🖥", 0, "server", parent=self.cards_frame)
        self.info_card("Status", "Verificando...", "🟡", 1, "status", parent=self.cards_frame)
        self.info_card("Uptime", "00:00:00", "⏱", 2, "uptime", parent=self.cards_frame)
        self.info_card("INI", "Não encontrado", "📄", 3, "ini", parent=self.cards_frame)

    def monitor_cards(self):
        self.monitor_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.monitor_frame.pack(fill="x", padx=28, pady=(0, 12))

        self.info_card("CPU", "--", "⚙", 0, "cpu", parent=self.monitor_frame)
        self.info_card("RAM", "--", "💾", 1, "ram", parent=self.monitor_frame)
        self.info_card("PID", "--", "🆔", 2, "pid", parent=self.monitor_frame)
        self.info_card("Processo", "--", "📟", 3, "processo", parent=self.monitor_frame)

    def info_card(self, title, value, icon, column, key, parent):
        card = ctk.CTkFrame(
            parent,
            fg_color=c("card"),
            corner_radius=16,
        )
        card.grid(row=0, column=column, padx=8, sticky="nsew")
        parent.grid_columnconfigure(column, weight=1)

        icon_label = ctk.CTkLabel(card, text=icon, font=("Arial", 24))
        icon_label.pack(anchor="w", padx=18, pady=(14, 4))

        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=("Arial", 13),
            text_color=c("muted"),
        )
        title_label.pack(anchor="w", padx=18)

        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=("Arial", 17, "bold"),
            text_color=c("text"),
        )
        value_label.pack(anchor="w", padx=18, pady=(2, 16))

        self.card_values[key] = value_label

    def control_center(self):
        wrapper = ctk.CTkFrame(self, fg_color="transparent")
        wrapper.pack(fill="x", padx=28, pady=(0, 12))

        server_controls = self.make_section(wrapper, "🚀 Controle do Servidor")
        install_controls = self.make_section(wrapper, "🛠 Instalação e Atualização")

        server_controls.pack(side="left", fill="both", expand=True, padx=(0, 8))
        install_controls.pack(side="right", fill="both", expand=True, padx=(8, 0))

        self.btn_start = ctk.CTkButton(
            server_controls,
            text="▶ Iniciar Servidor",
            height=38,
            fg_color=c("button"),
            hover_color=c("button_hover"),
            command=self.start_server,
        )
        self.btn_start.pack(fill="x", padx=18, pady=(8, 8))

        self.btn_stop = ctk.CTkButton(
            server_controls,
            text="⏹ Parar Servidor",
            height=38,
            fg_color=c("red_dark"),
            hover_color="#991b1b",
            command=self.stop_server,
        )
        self.btn_stop.pack(fill="x", padx=18, pady=8)

        self.btn_restart = ctk.CTkButton(
            server_controls,
            text="🔄 Reiniciar Servidor",
            height=38,
            fg_color=c("button_dark"),
            hover_color=c("button_dark_hover"),
            command=self.restart_server,
        )
        self.btn_restart.pack(fill="x", padx=18, pady=(8, 16))

        ctk.CTkButton(
            install_controls,
            text="⬇ Instalar Servidor via SteamCMD",
            height=38,
            fg_color=c("button"),
            hover_color=c("button_hover"),
            command=self.install_server,
        ).pack(fill="x", padx=18, pady=(8, 8))

        ctk.CTkButton(
            install_controls,
            text="🔄 Atualizar / Validar Servidor",
            height=38,
            fg_color=c("button_dark"),
            hover_color=c("button_dark_hover"),
            command=self.update_server,
        ).pack(fill="x", padx=18, pady=8)

        ctk.CTkButton(
            install_controls,
            text="🔍 Verificar Instalação",
            height=38,
            fg_color=c("button_dark"),
            hover_color=c("button_dark_hover"),
            command=self.check_installation,
        ).pack(fill="x", padx=18, pady=8)

        ctk.CTkButton(
            install_controls,
            text="🗑 Desinstalar Servidor",
            height=38,
            fg_color=c("red_dark"),
            hover_color="#991b1b",
            command=self.uninstall_server,
        ).pack(fill="x", padx=18, pady=(8, 16))

    def make_section(self, parent, title):
        section = ctk.CTkFrame(parent, fg_color=c("card"), corner_radius=16)

        label = ctk.CTkLabel(
            section,
            text=title,
            font=("Arial", 19, "bold"),
            text_color=c("text"),
        )
        label.pack(anchor="w", padx=18, pady=(16, 8))

        return section

    def output_panel(self):
        self.output = ctk.CTkTextbox(
            self,
            fg_color=c("card"),
            text_color=c("text"),
            corner_radius=16,
            font=("Consolas", 12),
            wrap="word",
            height=150,
        )
        self.output.pack(fill="both", expand=True, padx=28, pady=(0, 18))
        self.log("✅ PalForge v1.1 pronto.")
        self.log("✅ Monitor em tempo real ativo.")

    def log(self, message):
        if not hasattr(self, "output"):
            return

        self.output.insert("end", str(message) + "\n")
        self.output.see("end")

    def set_status(self, message):
        if hasattr(self.app, "status_text"):
            self.app.status_text.configure(text=f"PalForge 1.1  •  {message}")

    def on_show(self):
        self.is_visible = True
        self.auto_refresh_enabled = True
        self.refresh_status(force=True)

    def on_hide(self):
        self.is_visible = False
        self.auto_refresh_enabled = False

        if self.refresh_job is not None:
            try:
                self.after_cancel(self.refresh_job)
            except Exception:
                pass
            self.refresh_job = None

    def destroy(self):
        self.on_hide()
        super().destroy()

    def refresh_page(self):
        self.refresh_status(force=True)

    def _update_label(self, key, text, color=None):
        value = (str(text), color)

        if self.last_values.get(key) == value:
            return

        label = self.card_values.get(key)
        if label is None or not label.winfo_exists():
            return

        options = {"text": str(text)}
        if color is not None:
            options["text_color"] = color

        label.configure(**options)
        self.last_values[key] = value

    def refresh_status(self, force=False):
        if (not self.is_visible and not force) or self.refresh_running:
            return

        self.refresh_running = True

        server_name = "Não carregado"
        if getattr(self.app, "server_path", None):
            server_name = Path(self.app.server_path).name

        ini_status = (
            "Encontrado"
            if getattr(self.app, "ini_path", None)
            else "Não encontrado"
        )

        def worker():
            try:
                status = obter_status_processo()
            except Exception:
                status = {
                    "online": False,
                    "uptime": "00:00:00",
                    "cpu": "--",
                    "ram": "--",
                    "pid": "--",
                    "processo": "--",
                }

            try:
                self.after(
                    0,
                    lambda: self._apply_status(
                        status,
                        server_name,
                        ini_status,
                    ),
                )
            except Exception:
                self.refresh_running = False

        threading.Thread(target=worker, daemon=True).start()

    def _apply_status(self, status, server_name, ini_status):
        try:
            if not self.winfo_exists() or not self.is_visible:
                return

            online = bool(status.get("online", False))
            active_color = c("green") if online else c("text")

            self._update_label("server", server_name)
            self._update_label(
                "status",
                "🟢 Online" if online else "🔴 Offline",
                c("green") if online else "#f87171",
            )
            self._update_label(
                "uptime",
                status.get("uptime", "00:00:00"),
                active_color,
            )
            self._update_label(
                "cpu",
                status.get("cpu", "--"),
                active_color,
            )
            self._update_label(
                "ram",
                status.get("ram", "--"),
                active_color,
            )
            self._update_label(
                "pid",
                status.get("pid", "--"),
                active_color,
            )

            processo = str(status.get("processo", "--"))
            if len(processo) > 28:
                processo = processo[:25] + "..."

            self._update_label("processo", processo, active_color)
            self._update_label("ini", ini_status)

            state_key = "online" if online else "offline"
            if self.last_values.get("_buttons") != state_key:
                if online:
                    self.btn_start.configure(
                        state="disabled",
                        text="▶ Servidor já está online",
                    )
                else:
                    self.btn_start.configure(
                        state="normal",
                        text="▶ Iniciar Servidor",
                    )

                self.btn_stop.configure(state="normal")
                self.btn_restart.configure(state="normal")
                self.last_values["_buttons"] = state_key

        finally:
            self.refresh_running = False
            self._schedule_next()

    def _schedule_next(self):
        if not self.auto_refresh_enabled or not self.is_visible:
            return

        if self.refresh_job is not None:
            try:
                self.after_cancel(self.refresh_job)
            except Exception:
                pass

        self.refresh_job = self.after(
            self.REFRESH_INTERVAL_MS,
            self.refresh_status,
        )

    def schedule_refresh(self):
        self.on_show()

    def choose_server_folder(self):
        initial_dir = str(self.app.server_path) if getattr(self.app, "server_path", None) else ""

        folder = filedialog.askdirectory(
            title="Escolha a pasta do servidor Palworld",
            initialdir=initial_dir if initial_dir else None,
        )

        if not folder:
            return None

        return Path(folder)

    def install_server(self):
        folder = filedialog.askdirectory(title="Escolha onde instalar o servidor Palworld")

        if not folder:
            return

        self.run_thread(
            target=lambda: self._install_or_update(Path(folder), install=True)
        )

    def update_server(self):
        folder = self.app.server_path or self.choose_server_folder()

        if not folder:
            return

        online = processo_rodando()
        restart_after = False

        if online:
            confirm = messagebox.askyesno(
                "Servidor online",
                "O servidor está online.\n\nDeseja parar, atualizar e iniciar novamente?"
            )

            if not confirm:
                return

            restart_after = True
            parar_servidor()
            self.safe_log("Servidor parado para atualização.")

        self.run_thread(
            target=lambda: self._install_or_update(Path(folder), install=False, restart_after=restart_after)
        )

    def _install_or_update(self, folder, install=True, restart_after=False):
        try:
            action = "Instalando" if install else "Atualizando"
            self.safe_log(f"{action} servidor em: {folder}")

            instalar_ou_atualizar_servidor(
                folder,
                log_callback=self.safe_log,
            )

            self.safe_log("Operação concluída com sucesso.")
            self.safe_log("Carregando servidor no PalForge...")

            self.app.after(0, lambda: self.app.carregar_servidor(folder, salvar=True, mostrar_mensagem=False))

            if restart_after:
                self.safe_log("Iniciando servidor novamente...")
                iniciar_servidor(folder, argumentos_extra=[
                    "-useperfthreads",
                    "-NoAsyncLoadingThread",
                    "-UseMultithreadForDS",
                ])

            self.app.after(0, self.refresh_status)
            self.app.after(0, lambda: messagebox.showinfo("SteamCMD", "Operação concluída com sucesso."))

        except Exception as erro:
            mensagem = str(erro) or "Erro desconhecido durante operação SteamCMD."
            self.safe_log(f"ERRO: {mensagem}")
            self.app.after(0, lambda m=mensagem: messagebox.showerror("Erro SteamCMD", m))

    def check_installation(self):
        folder = self.app.server_path or self.choose_server_folder()

        if not folder:
            return

        checks = verificar_instalacao(folder)

        linhas = ["Resultado da verificação:\n"]

        for nome, ok in checks.items():
            linhas.append(f"{'✅' if ok else '❌'} {nome}")

        self.log("\n".join(linhas))
        messagebox.showinfo("Verificação", "\n".join(linhas))

    def uninstall_server(self):
        folder = self.app.server_path or self.choose_server_folder()

        if not folder:
            return

        try:
            validar_pasta_desinstalacao(folder)
        except Exception as erro:
            messagebox.showerror("Não é possível desinstalar", str(erro))
            return

        confirm = messagebox.askyesno(
            "Desinstalar servidor",
            f"Deseja desinstalar o servidor desta pasta?\n\n{folder}\n\n"
            "O mundo, as configurações (Pal/Saved) e os backups serão mantidos.\n"
            "Os mods instalados serão removidos."
        )

        if not confirm:
            return

        try:
            if processo_rodando():
                parar_servidor()

            desinstalar_servidor(folder)

            self.log("Servidor desinstalado com preservação de saves/configs/backups.")
            self.refresh_status()
            messagebox.showinfo("Desinstalado", "Servidor desinstalado com sucesso.")
        except Exception as erro:
            messagebox.showerror("Erro ao desinstalar", str(erro))

    def start_server(self):
        folder = self.app.server_path or self.choose_server_folder()

        if not folder:
            return

        try:
            iniciar_servidor(folder, argumentos_extra=[
                "-useperfthreads",
                "-NoAsyncLoadingThread",
                "-UseMultithreadForDS",
            ])

            self.log("Servidor iniciado.")
            self.set_status("Servidor iniciado")
            self.app.after(2000, self.refresh_status)
        except Exception as erro:
            messagebox.showerror("Erro ao iniciar", str(erro))

    def stop_server(self):
        confirm = messagebox.askyesno(
            "Parar servidor",
            "Deseja parar o servidor agora?"
        )

        if not confirm:
            return

        try:
            ok = parar_servidor()

            if ok:
                self.log("Servidor parado.")
                self.set_status("Servidor parado")
            else:
                self.log("Nenhum processo do servidor foi encontrado.")

            self.app.after(1000, self.refresh_status)
        except Exception as erro:
            messagebox.showerror("Erro ao parar", str(erro))

    def restart_server(self):
        folder = self.app.server_path or self.choose_server_folder()

        if not folder:
            return

        try:
            reiniciar_servidor(folder, argumentos_extra=[
                "-useperfthreads",
                "-NoAsyncLoadingThread",
                "-UseMultithreadForDS",
            ])

            self.log("Servidor reiniciado.")
            self.set_status("Servidor reiniciado")
            self.app.after(2500, self.refresh_status)
        except Exception as erro:
            messagebox.showerror("Erro ao reiniciar", str(erro))

    def run_thread(self, target):
        thread = threading.Thread(target=target, daemon=True)
        thread.start()

    def safe_log(self, message):
        self.app.after(0, lambda: self.log(message))
