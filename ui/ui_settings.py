"""
=============================================
PalForge
Palworld Server Manager

Arquivo: ui_settings.py
Versão: 1.0.0
Autor: Bleidex Games & OpenAI
=============================================
"""

import os
from pathlib import Path
from tkinter import messagebox
import subprocess

import customtkinter as ctk

from core.version import APP_NAME, APP_SUBTITLE, VERSION, AUTHOR
from core.settings_manager import obter_server_path, salvar_server_path
from core.preferences_manager import carregar_preferencias, salvar_preferencias, resetar_preferencias


class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="#0f1117", corner_radius=0)

        self.app = app
        self.preferences = carregar_preferencias()

        self.theme_var = ctk.StringVar(value=self.preferences.get("theme", "Dark"))
        self.language_var = ctk.StringVar(value=self.preferences.get("language", "pt-BR"))
        self.auto_backup_var = ctk.BooleanVar(value=self.preferences.get("auto_backup_before_save", True))
        self.open_last_var = ctk.BooleanVar(value=self.preferences.get("open_last_server", True))
        self.dashboard_refresh_var = ctk.BooleanVar(value=self.preferences.get("dashboard_auto_refresh", False))
        self.check_updates_var = ctk.BooleanVar(value=self.preferences.get("check_updates", False))
        self.backup_limit_var = ctk.StringVar(value=str(self.preferences.get("backup_limit", 30)))

        self.pack(fill="both", expand=True)
        self.build()

    def build(self):
        self.header()

        self.scroll = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0,
        )
        self.scroll.pack(fill="both", expand=True, padx=28, pady=(0, 18))

        self.section_appearance()
        self.section_server()
        self.section_backups()
        self.section_startup()
        self.section_about()
        self.footer()

    def header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(22, 10))

        title = ctk.CTkLabel(
            header,
            text="Configurações",
            font=("Arial", 30, "bold"),
            text_color="white",
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header,
            text="Preferências do PalForge.",
            font=("Arial", 14),
            text_color="#9aa4b2",
        )
        subtitle.pack(anchor="w", pady=(4, 0))

    def make_section(self, title, subtitle=None):
        section = ctk.CTkFrame(self.scroll, fg_color="#151923", corner_radius=16)
        section.pack(fill="x", pady=10)

        label = ctk.CTkLabel(
            section,
            text=title,
            font=("Arial", 20, "bold"),
            text_color="white",
        )
        label.pack(anchor="w", padx=22, pady=(18, 4))

        if subtitle:
            sub = ctk.CTkLabel(
                section,
                text=subtitle,
                font=("Arial", 12),
                text_color="#9aa4b2",
            )
            sub.pack(anchor="w", padx=22, pady=(0, 14))

        return section

    def section_appearance(self):
        section = self.make_section("🎨 Aparência", "Tema e idioma da interface.")

        row = ctk.CTkFrame(section, fg_color="transparent")
        row.pack(fill="x", padx=22, pady=(4, 18))

        theme_label = ctk.CTkLabel(row, text="Tema", text_color="#d1d5db", width=120, anchor="w")
        theme_label.pack(side="left")

        theme_combo = ctk.CTkComboBox(
            row,
            values=["Dark", "Light"],
            variable=self.theme_var,
            width=160,
        )
        theme_combo.pack(side="left", padx=(0, 24))

        language_label = ctk.CTkLabel(row, text="Idioma", text_color="#d1d5db", width=120, anchor="w")
        language_label.pack(side="left")

        language_combo = ctk.CTkComboBox(
            row,
            values=["pt-BR", "en-US", "es-ES"],
            variable=self.language_var,
            width=160,
        )
        language_combo.pack(side="left")

    def section_server(self):
        section = self.make_section("📁 Servidor", "Servidor padrão salvo no PalForge.")

        saved_path = obter_server_path() or "Nenhum servidor salvo"

        self.server_path_label = ctk.CTkLabel(
            section,
            text=f"Servidor salvo:\n{saved_path}",
            font=("Arial", 13),
            text_color="#d1d5db",
            justify="left",
            wraplength=850,
        )
        self.server_path_label.pack(anchor="w", padx=22, pady=(4, 14))

        buttons = ctk.CTkFrame(section, fg_color="transparent")
        buttons.pack(anchor="w", padx=22, pady=(0, 18))

        ctk.CTkButton(
            buttons,
            text="📁 Alterar pelo Dashboard",
            width=180,
            height=36,
            fg_color="#374151",
            hover_color="#4b5563",
            command=lambda: self.app.show_page("dashboard"),
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            buttons,
            text="📂 Abrir Pasta",
            width=130,
            height=36,
            command=self.abrir_pasta_servidor,
        ).pack(side="left", padx=8)

        ctk.CTkButton(
            buttons,
            text="🧹 Limpar Caminho",
            width=150,
            height=36,
            fg_color="#7f1d1d",
            hover_color="#991b1b",
            command=self.limpar_caminho_servidor,
        ).pack(side="left", padx=8)

    def section_backups(self):
        section = self.make_section("💾 Backups", "Preferências para backups automáticos.")

        auto = ctk.CTkSwitch(
            section,
            text="Criar backup automaticamente antes de salvar configurações",
            variable=self.auto_backup_var,
            progress_color="#1f6aa5",
            text_color="#d1d5db",
        )
        auto.pack(anchor="w", padx=22, pady=(8, 12))

        row = ctk.CTkFrame(section, fg_color="transparent")
        row.pack(anchor="w", padx=22, pady=(0, 18))

        label = ctk.CTkLabel(row, text="Quantidade máxima de backups", text_color="#d1d5db")
        label.pack(side="left", padx=(0, 12))

        entry = ctk.CTkEntry(row, textvariable=self.backup_limit_var, width=80)
        entry.pack(side="left")

    def section_startup(self):
        section = self.make_section("🚀 Inicialização", "Comportamento ao abrir o PalForge.")

        ctk.CTkSwitch(
            section,
            text="Abrir último servidor automaticamente",
            variable=self.open_last_var,
            progress_color="#1f6aa5",
            text_color="#d1d5db",
        ).pack(anchor="w", padx=22, pady=(8, 10))

        ctk.CTkSwitch(
            section,
            text="Atualizar Dashboard automaticamente",
            variable=self.dashboard_refresh_var,
            progress_color="#1f6aa5",
            text_color="#d1d5db",
        ).pack(anchor="w", padx=22, pady=10)

        ctk.CTkSwitch(
            section,
            text="Verificar atualizações ao iniciar",
            variable=self.check_updates_var,
            progress_color="#1f6aa5",
            text_color="#d1d5db",
        ).pack(anchor="w", padx=22, pady=(10, 18))

    def section_about(self):
        section = self.make_section("ℹ Sobre", "Informações do projeto.")

        about = ctk.CTkLabel(
            section,
            text=(
                f"{APP_NAME}\n"
                f"{APP_SUBTITLE}\n\n"
                f"Versão: {VERSION}\n"
                f"Autor: {AUTHOR}\n\n"
                "Objetivo: configurar servidores de Palworld de forma simples, organizada e gratuita."
            ),
            font=("Arial", 14),
            text_color="#d1d5db",
            justify="left",
        )
        about.pack(anchor="w", padx=22, pady=(8, 18))

    def footer(self):
        footer = ctk.CTkFrame(self, fg_color="#151923", corner_radius=14)
        footer.pack(fill="x", padx=28, pady=(0, 18))

        ctk.CTkButton(
            footer,
            text="↩ Restaurar Padrões",
            width=160,
            height=38,
            fg_color="#374151",
            hover_color="#4b5563",
            command=self.restaurar_padroes,
        ).pack(side="left", padx=18, pady=14)

        ctk.CTkButton(
            footer,
            text="💾 Salvar Preferências",
            width=190,
            height=38,
            font=("Arial", 13, "bold"),
            command=self.salvar,
        ).pack(side="right", padx=18, pady=14)

    def salvar(self):
        try:
            backup_limit = int(self.backup_limit_var.get().strip())
            if backup_limit < 1:
                raise ValueError
        except Exception:
            messagebox.showwarning("Valor inválido", "A quantidade máxima de backups precisa ser um número maior que zero.")
            return

        dados = {
            "theme": self.theme_var.get(),
            "language": self.language_var.get(),
            "auto_backup_before_save": self.auto_backup_var.get(),
            "backup_limit": backup_limit,
            "open_last_server": self.open_last_var.get(),
            "dashboard_auto_refresh": self.dashboard_refresh_var.get(),
            "check_updates": self.check_updates_var.get(),
        }

        salvar_preferencias(dados)
        ctk.set_appearance_mode(dados["theme"])

        self.set_status("Preferências salvas")
        messagebox.showinfo("Configurações", "Preferências salvas com sucesso.")

    def restaurar_padroes(self):
        confirmar = messagebox.askyesno(
            "Restaurar padrões",
            "Deseja restaurar as preferências padrão do PalForge?"
        )

        if not confirmar:
            return

        dados = resetar_preferencias()

        self.theme_var.set(dados["theme"])
        self.language_var.set(dados["language"])
        self.auto_backup_var.set(dados["auto_backup_before_save"])
        self.open_last_var.set(dados["open_last_server"])
        self.dashboard_refresh_var.set(dados["dashboard_auto_refresh"])
        self.check_updates_var.set(dados["check_updates"])
        self.backup_limit_var.set(str(dados["backup_limit"]))

        ctk.set_appearance_mode(dados["theme"])
        self.set_status("Preferências restauradas")

    def abrir_pasta_servidor(self):
        caminho = obter_server_path()

        if not caminho:
            messagebox.showwarning("Nenhum servidor", "Nenhum servidor salvo.")
            return

        path = Path(caminho)

        if not path.exists():
            messagebox.showwarning("Pasta não encontrada", "A pasta do servidor salvo não existe mais.")
            return

        if os.name == "nt":
            os.startfile(path)
        else:
            subprocess.Popen(["xdg-open", str(path)])

    def limpar_caminho_servidor(self):
        confirmar = messagebox.askyesno(
            "Limpar servidor salvo",
            "Deseja remover o caminho do servidor salvo?"
        )

        if not confirmar:
            return

        salvar_server_path("")
        self.app.server_path = None
        self.app.ini_path = None
        self.app.mods_path = None

        self.server_path_label.configure(text="Servidor salvo:\nNenhum servidor salvo")

        if hasattr(self.app, "server_status"):
            self.app.server_status.configure(text="Nenhum servidor carregado", text_color="#9aa4b2")

        self.set_status("Caminho do servidor limpo")

    def set_status(self, message):
        if hasattr(self.app, "status_text"):
            self.app.status_text.configure(text=f"PalForge 1.0  •  {message}")
