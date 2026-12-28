"""
=============================================
PalForge
Palworld Server Manager

Arquivo: ui_logs.py
Versão: 1.1.1
Autor: Bleidex Games & OpenAI
=============================================
"""

from pathlib import Path
from tkinter import messagebox
import threading

import customtkinter as ctk

from core.log_manager import (
    filtrar_logs,
    limpar_logs,
    log_info,
    LOG_FILE,
    encontrar_log_servidor,
    ler_final_arquivo,
    ler_novas_linhas,
)
from core.theme import c


class LogsPage(ctk.CTkFrame):
    REFRESH_INTERVAL_MS = 2000
    MAX_VISIBLE_LINES = 3000

    def __init__(self, parent, app):
        super().__init__(parent, fg_color=c("bg"), corner_radius=0)

        self.app = app

        self.search_var = ctk.StringVar(value="")
        self.filter_var = ctk.StringVar(value="Todos")
        self.source_var = ctk.StringVar(value="Servidor")

        self.server_log_path = None
        self.server_log_position = 0
        self.server_lines = []

        self.refresh_job = None
        self.is_visible = False
        self.reading = False

        self.pack(fill="both", expand=True)
        self.build()

    def build(self):
        self.header()
        self.toolbar()
        self.log_area()

    def header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(22, 10))

        title = ctk.CTkLabel(
            header,
            text="📜 Logs",
            font=("Arial", 30, "bold"),
            text_color=c("text"),
        )
        title.pack(anchor="w")

        self.subtitle = ctk.CTkLabel(
            header,
            text="Logs reais do servidor e histórico do PalForge.",
            font=("Arial", 14),
            text_color=c("muted"),
        )
        self.subtitle.pack(anchor="w", pady=(4, 0))

    def toolbar(self):
        bar = ctk.CTkFrame(self, fg_color=c("card"), corner_radius=14)
        bar.pack(fill="x", padx=28, pady=(0, 12))

        source = ctk.CTkSegmentedButton(
            bar,
            values=["Servidor", "PalForge"],
            variable=self.source_var,
            command=self.change_source,
            height=38,
            width=230,
            selected_color=c("sidebar_active"),
            selected_hover_color=c("button_hover"),
            unselected_color=c("button_dark"),
            unselected_hover_color=c("button_dark_hover"),
        )
        source.pack(side="left", padx=16, pady=12)
        source.set("Servidor")

        search = ctk.CTkEntry(
            bar,
            textvariable=self.search_var,
            placeholder_text="🔎 Pesquisar...",
            height=38,
            width=280,
        )
        search.pack(side="left", padx=(0, 12), pady=12)
        search.bind("<KeyRelease>", lambda _e: self.render_current())

        self.filter_combo = ctk.CTkComboBox(
            bar,
            values=["Todos", "INFO", "WARN", "ERROR"],
            variable=self.filter_var,
            width=130,
            height=38,
            command=lambda _value: self.render_current(),
        )
        self.filter_combo.pack(side="left", padx=(0, 12), pady=12)
        self.filter_combo.set("Todos")

        ctk.CTkButton(
            bar,
            text="🔄 Atualizar",
            width=125,
            height=38,
            fg_color=c("button_dark"),
            hover_color=c("button_dark_hover"),
            command=self.force_refresh,
        ).pack(side="left", padx=(0, 12), pady=12)

        self.btn_clear = ctk.CTkButton(
            bar,
            text="🧹 Limpar",
            width=110,
            height=38,
            fg_color=c("red_dark"),
            hover_color="#991b1b",
            command=self.clear_current,
        )
        self.btn_clear.pack(side="right", padx=16, pady=12)

    def log_area(self):
        self.log_box = ctk.CTkTextbox(
            self,
            fg_color=c("card"),
            text_color=c("text"),
            corner_radius=16,
            font=("Consolas", 13),
            wrap="none",
        )
        self.log_box.pack(fill="both", expand=True, padx=28, pady=(0, 18))

        self.log_box.insert(
            "1.0",
            "Aguardando leitura dos logs do servidor...\n",
        )
        self.log_box.configure(state="disabled")

    def on_show(self):
        self.is_visible = True
        self.force_refresh()
        self.schedule_refresh()

    def on_hide(self):
        self.is_visible = False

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
        self.force_refresh()

    def change_source(self, _value=None):
        servidor = self.source_var.get() == "Servidor"

        if servidor:
            self.filter_combo.configure(state="disabled")
            self.btn_clear.configure(state="disabled")
        else:
            self.filter_combo.configure(state="normal")
            self.btn_clear.configure(state="normal")

        self.force_refresh()

    def force_refresh(self):
        if self.reading:
            return

        if self.source_var.get() == "Servidor":
            self.refresh_server_log(force=True)
        else:
            self.render_palforge_logs()

    def schedule_refresh(self):
        if not self.is_visible:
            return

        if self.refresh_job is not None:
            try:
                self.after_cancel(self.refresh_job)
            except Exception:
                pass

        self.refresh_job = self.after(
            self.REFRESH_INTERVAL_MS,
            self._scheduled_refresh,
        )

    def _scheduled_refresh(self):
        if not self.is_visible:
            return

        if self.source_var.get() == "Servidor":
            self.refresh_server_log(force=False)

        self.schedule_refresh()

    def refresh_server_log(self, force=False):
        if self.reading:
            return

        self.reading = True

        server_path = getattr(self.app, "server_path", None)

        def worker():
            try:
                log_path = encontrar_log_servidor(server_path)

                if not log_path:
                    result = {
                        "path": None,
                        "lines": [],
                        "position": 0,
                        "replace": True,
                    }
                elif (
                    force
                    or self.server_log_path != log_path
                    or self.server_log_position == 0
                ):
                    lines = ler_final_arquivo(log_path)
                    result = {
                        "path": log_path,
                        "lines": lines,
                        "position": log_path.stat().st_size,
                        "replace": True,
                    }
                else:
                    lines, position = ler_novas_linhas(
                        log_path,
                        self.server_log_position,
                    )
                    result = {
                        "path": log_path,
                        "lines": lines,
                        "position": position,
                        "replace": False,
                    }

                self.after(0, lambda: self.apply_server_result(result))

            except Exception as erro:
                self.after(
                    0,
                    lambda: self.show_message(
                        f"Erro ao ler log do servidor:\n{erro}"
                    ),
                )

        threading.Thread(target=worker, daemon=True).start()

    def apply_server_result(self, result):
        try:
            log_path = result["path"]

            if not log_path:
                self.server_log_path = None
                self.server_log_position = 0
                self.server_lines = []

                self.show_message(
                    "Nenhum arquivo .log foi encontrado em:\n"
                    "Pal/Saved/Logs\n\n"
                    "Inicie o servidor e volte a esta tela."
                )
                self.subtitle.configure(
                    text="Arquivo de log do servidor ainda não localizado."
                )
                return

            self.server_log_path = Path(log_path)
            self.server_log_position = result["position"]

            if result["replace"]:
                self.server_lines = list(result["lines"])
            elif result["lines"]:
                self.server_lines.extend(result["lines"])

            if len(self.server_lines) > self.MAX_VISIBLE_LINES:
                self.server_lines = self.server_lines[-self.MAX_VISIBLE_LINES:]

            self.subtitle.configure(
                text=f"Servidor: {self.server_log_path.name}"
            )
            self.render_server_lines()

        finally:
            self.reading = False

    def render_server_lines(self):
        texto_busca = self.search_var.get().strip().lower()

        linhas = self.server_lines

        if texto_busca:
            linhas = [
                linha
                for linha in linhas
                if texto_busca in linha.lower()
            ]

        self.set_text(
            "\n".join(linhas)
            if linhas
            else "Nenhuma linha encontrada no log do servidor."
        )

        self.set_status(
            f"{len(linhas)} linhas do servidor exibidas"
        )

    def render_palforge_logs(self):
        linhas = filtrar_logs(
            texto=self.search_var.get(),
            tipo=self.filter_var.get(),
        )

        self.subtitle.configure(
            text=f"PalForge: {LOG_FILE}"
        )

        self.set_text(
            "\n".join(linhas)
            if linhas
            else "Nenhum log do PalForge encontrado."
        )

        self.set_status(
            f"{len(linhas)} logs do PalForge exibidos"
        )

    def render_current(self):
        if self.source_var.get() == "Servidor":
            self.render_server_lines()
        else:
            self.render_palforge_logs()

    def set_text(self, text):
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.insert("1.0", text + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def show_message(self, message):
        self.set_text(message)
        self.reading = False

    def clear_current(self):
        if self.source_var.get() == "Servidor":
            messagebox.showinfo(
                "Log do servidor",
                "Por segurança, o PalForge não apaga o log real do servidor.",
            )
            return

        confirmar = messagebox.askyesno(
            "Limpar logs",
            "Tem certeza que deseja apagar o histórico do PalForge?",
        )

        if not confirmar:
            return

        limpar_logs()
        self.render_palforge_logs()
        self.set_status("Logs do PalForge limpos")

    def set_status(self, message):
        if hasattr(self.app, "status_text"):
            self.app.status_text.configure(
                text=f"PalForge 1.1.1  •  {message}"
            )
