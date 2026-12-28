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

from core.theme import FONT, c

from core.version import APP_NAME, APP_SUBTITLE, VERSION, AUTHOR
from core.settings_manager import obter_server_path, salvar_server_path
from core.preferences_manager import carregar_preferencias, salvar_preferencias, resetar_preferencias


class SettingsPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color=c("bg"), corner_radius=0)

        self.app = app
        self.preferences = carregar_preferencias()

        p = self.preferences
        self.auto_backup_var = ctk.BooleanVar(value=p["auto_backup_before_save"])
        self.open_last_var = ctk.BooleanVar(value=p["open_last_server"])
        self.backup_limit_var = ctk.StringVar(value=str(p["backup_limit"]))
        self.world_enabled_var = ctk.BooleanVar(value=p["world_backup_enabled"])
        self.world_hours_var = ctk.StringVar(value=str(p["world_backup_hours"]))
        self.world_limit_var = ctk.StringVar(value=str(p["world_backup_limit"]))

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
            font=(FONT, 30, "bold"),
            text_color=c("text"),
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header,
            text="Preferências do PalForge.",
            font=(FONT, 14),
            text_color=c("muted"),
        )
        subtitle.pack(anchor="w", pady=(4, 0))

    def make_section(self, title, subtitle=None):
        section = ctk.CTkFrame(self.scroll, fg_color=c("card"), corner_radius=16)
        section.pack(fill="x", pady=10)

        label = ctk.CTkLabel(
            section,
            text=title,
            font=(FONT, 20, "bold"),
            text_color=c("text"),
        )
        label.pack(anchor="w", padx=22, pady=(18, 4))

        if subtitle:
            sub = ctk.CTkLabel(
                section,
                text=subtitle,
                font=(FONT, 12),
                text_color=c("muted"),
            )
            sub.pack(anchor="w", padx=22, pady=(0, 14))

        return section

    def section_server(self):
        section = self.make_section("📁 Servidor", "Servidor padrão salvo no PalForge.")

        saved_path = obter_server_path() or "Nenhum servidor salvo"

        self.server_path_label = ctk.CTkLabel(
            section,
            text=f"Servidor salvo:\n{saved_path}",
            font=(FONT, 13),
            text_color=c("text"),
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
            fg_color=c("button_dark"),
            hover_color=c("button_dark_hover"),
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
            fg_color=c("red_dark"),
            hover_color=c("red_hover"),
            command=self.limpar_caminho_servidor,
        ).pack(side="left", padx=8)

    def opcao(self, section, texto, variavel):
        ctk.CTkSwitch(section, text=texto, variable=variavel).pack(anchor="w", padx=22, pady=(4, 10))

    def numero(self, section, texto, variavel):
        row = ctk.CTkFrame(section, fg_color="transparent")
        row.pack(anchor="w", padx=22, pady=(0, 12))
        ctk.CTkEntry(row, textvariable=variavel, width=70).pack(side="left", padx=(0, 12))
        ctk.CTkLabel(row, text=texto, text_color=c("text")).pack(side="left")

    def section_backups(self):
        section = self.make_section(
            "🌍 Backup automático do mundo",
            "Funciona com o servidor ligado e o PalForge aberto. Os backups manuais nunca são apagados.",
        )
        self.opcao(section, "Fazer backup do mundo automaticamente", self.world_enabled_var)
        self.numero(section, "horas entre um backup e outro", self.world_hours_var)
        self.numero(section, "backups automáticos guardados por servidor", self.world_limit_var)

        section = self.make_section(
            "💾 Backup das configurações", "Cópias do PalWorldSettings.ini.",
        )
        self.opcao(section, "Criar um backup antes de salvar alterações", self.auto_backup_var)
        self.numero(section, "backups guardados (os mais antigos são apagados)", self.backup_limit_var)

    def section_startup(self):
        section = self.make_section("🚀 Inicialização", "Comportamento ao abrir o PalForge.")
        self.opcao(section, "Abrir o último servidor automaticamente", self.open_last_var)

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
            font=(FONT, 14),
            text_color=c("text"),
            justify="left",
        )
        about.pack(anchor="w", padx=22, pady=(8, 18))

    def footer(self):
        footer = ctk.CTkFrame(self, fg_color=c("card"), corner_radius=14)
        footer.pack(fill="x", padx=28, pady=(0, 18))

        ctk.CTkButton(
            footer,
            text="↩ Restaurar Padrões",
            width=160,
            height=38,
            fg_color=c("button_dark"),
            hover_color=c("button_dark_hover"),
            command=self.restaurar_padroes,
        ).pack(side="left", padx=18, pady=14)

        ctk.CTkButton(
            footer,
            text="💾 Salvar Preferências",
            width=190,
            height=38,
            font=(FONT, 13, "bold"),
            command=self.salvar,
        ).pack(side="right", padx=18, pady=14)

    def salvar(self):
        numeros = {}

        for chave, variavel, nome in (
            ("world_backup_hours", self.world_hours_var, "Horas entre backups do mundo"),
            ("world_backup_limit", self.world_limit_var, "Backups automáticos do mundo"),
            ("backup_limit", self.backup_limit_var, "Backups das configurações"),
        ):
            texto = variavel.get().strip()

            if not (texto.isascii() and texto.isdigit() and 1 <= int(texto) <= 999):
                messagebox.showwarning("Valor inválido", f"{nome}: use um número de 1 a 999.")
                return

            numeros[chave] = int(texto)

        salvar_preferencias({
            "auto_backup_before_save": self.auto_backup_var.get(),
            "open_last_server": self.open_last_var.get(),
            "world_backup_enabled": self.world_enabled_var.get(),
            **numeros,
        })

        self.set_status("Preferências salvas")
        messagebox.showinfo("Configurações", "Preferências salvas com sucesso.")

    def restaurar_padroes(self):
        if not messagebox.askyesno(
            "Restaurar padrões", "Deseja restaurar as preferências padrão do PalForge?"
        ):
            return

        dados = resetar_preferencias()

        self.auto_backup_var.set(dados["auto_backup_before_save"])
        self.open_last_var.set(dados["open_last_server"])
        self.backup_limit_var.set(str(dados["backup_limit"]))
        self.world_enabled_var.set(dados["world_backup_enabled"])
        self.world_hours_var.set(str(dados["world_backup_hours"]))
        self.world_limit_var.set(str(dados["world_backup_limit"]))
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
            self.app.server_status.configure(text="Nenhum servidor carregado", text_color=c("muted"))

        self.set_status("Caminho do servidor limpo")

    def set_status(self, message):
        self.app.set_status(message)
