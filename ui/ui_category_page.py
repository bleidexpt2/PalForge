"""
=============================================
PalForge
Palworld Server Manager

Arquivo: ui_category_page.py
Versão: 0.2.0
Autor: Bleidex Games & OpenAI
=============================================
"""

import shutil
from datetime import datetime
from tkinter import messagebox

import customtkinter as ctk

from core.paths import BACKUP_DIR
from core.parser_ini import PalworldConfigParser
from core.config_schema import get_fields_by_category
from ui.ui_builder import ConfigUIBuilder


class ConfigCategoryPage(ctk.CTkFrame):
    """Página genérica para editar uma categoria do config_schema."""

    def __init__(self, parent, app, category_name, title, subtitle):
        super().__init__(parent, fg_color="#0f1117", corner_radius=0)

        self.app = app
        self.category_name = category_name
        self.title = title
        self.subtitle = subtitle

        self.parser = PalworldConfigParser()
        self.fields = {}
        self.search_var = ctk.StringVar(value="")
        self.help_textbox = None

        self.pack(fill="both", expand=True)
        self.build()

    def build(self):
        self.clear()

        if not self.app.ini_path:
            self.empty_state()
            return

        try:
            self.parser.load(self.app.ini_path)
        except Exception as erro:
            self.error_state(str(erro))
            return

        self.header()
        self.toolbar()
        self.main_area()
        self.footer_buttons()

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(22, 10))

        title = ctk.CTkLabel(
            header,
            text=self.title,
            font=("Arial", 30, "bold"),
            text_color="white",
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header,
            text=self.subtitle,
            font=("Arial", 14),
            text_color="#9aa4b2",
        )
        subtitle.pack(anchor="w", pady=(4, 0))

    def toolbar(self):
        bar = ctk.CTkFrame(self, fg_color="#151923", corner_radius=14)
        bar.pack(fill="x", padx=28, pady=(0, 10))

        search = ctk.CTkEntry(
            bar,
            textvariable=self.search_var,
            placeholder_text="🔎 Pesquisar nesta categoria...",
            height=38,
            width=360,
        )
        search.pack(side="left", padx=16, pady=12)
        search.bind("<KeyRelease>", lambda _e: self.rebuild_content())

        total = len(get_fields_by_category(self.category_name))
        total_label = ctk.CTkLabel(
            bar,
            text=f"{total} configurações em {self.category_name}",
            text_color="#9aa4b2",
            font=("Arial", 12),
        )
        total_label.pack(side="right", padx=16)

    def main_area(self):
        self.main_wrapper = ctk.CTkFrame(self, fg_color="transparent")
        self.main_wrapper.pack(fill="both", expand=True, padx=28, pady=(0, 8))

        self.main_wrapper.grid_columnconfigure(0, weight=4)
        self.main_wrapper.grid_columnconfigure(1, weight=1)
        self.main_wrapper.grid_rowconfigure(0, weight=1)

        self.scroll = ctk.CTkScrollableFrame(
            self.main_wrapper,
            fg_color="transparent",
            corner_radius=0,
        )
        self.scroll.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        self.help_panel = ctk.CTkFrame(
            self.main_wrapper,
            fg_color="#151923",
            corner_radius=16,
            width=300,
        )
        self.help_panel.grid(row=0, column=1, sticky="nsew")
        self.help_panel.grid_propagate(False)

        self.build_help_panel()
        self.build_dynamic_fields()

    def rebuild_content(self):
        if hasattr(self, "scroll"):
            for widget in self.scroll.winfo_children():
                widget.destroy()

            self.fields = {}
            self.build_dynamic_fields()

    def build_help_panel(self):
        title = ctk.CTkLabel(
            self.help_panel,
            text="💡 Ajuda",
            font=("Arial", 20, "bold"),
            text_color="white",
        )
        title.pack(anchor="w", padx=18, pady=(18, 8))

        self.help_textbox = ctk.CTkTextbox(
            self.help_panel,
            fg_color="#0f1117",
            text_color="#d1d5db",
            corner_radius=12,
            wrap="word",
        )
        self.help_textbox.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        self.help_textbox.insert("1.0", "Clique em uma configuração para ver detalhes aqui.")
        self.help_textbox.configure(state="disabled")

    def build_dynamic_fields(self):
        fields = get_fields_by_category(
            self.category_name,
            beginner=False,
            search_text=self.search_var.get(),
        )

        if not fields:
            label = ctk.CTkLabel(
                self.scroll,
                text="Nenhuma configuração encontrada.",
                font=("Arial", 18, "bold"),
                text_color="white",
            )
            label.pack(pady=40)
            return

        section = self.make_section(self.category_name)
        builder = ConfigUIBuilder(self, self.parser)

        row = 1
        col = 0

        for field in fields:
            builder.build_field(section, field, row, col)

            if col == 0:
                col = 2
            else:
                col = 0
                row += 1

    def make_section(self, title):
        section = ctk.CTkFrame(self.scroll, fg_color="#151923", corner_radius=16)
        section.pack(fill="x", pady=10)

        label = ctk.CTkLabel(
            section,
            text=title,
            font=("Arial", 20, "bold"),
            text_color="white",
        )
        label.grid(row=0, column=0, columnspan=4, sticky="w", padx=18, pady=(16, 12))

        section.grid_columnconfigure(0, weight=0)
        section.grid_columnconfigure(1, weight=1)
        section.grid_columnconfigure(2, weight=0)
        section.grid_columnconfigure(3, weight=1)

        return section

    def footer_buttons(self):
        footer = ctk.CTkFrame(self, fg_color="#151923", corner_radius=14)
        footer.pack(fill="x", padx=28, pady=(8, 18))

        info = ctk.CTkLabel(
            footer,
            text=f"Arquivo: {self.app.ini_path}",
            font=("Arial", 12),
            text_color="#9aa4b2",
            wraplength=740,
            justify="left",
        )
        info.pack(side="left", padx=18, pady=14)

        btn_reload = ctk.CTkButton(
            footer,
            text="🔄 Recarregar",
            width=130,
            height=38,
            fg_color="#374151",
            hover_color="#4b5563",
            command=self.reload,
        )
        btn_reload.pack(side="right", padx=(8, 18), pady=14)

        btn_save = ctk.CTkButton(
            footer,
            text="💾 Aplicar Alterações",
            width=190,
            height=38,
            font=("Arial", 13, "bold"),
            command=self.save_changes,
        )
        btn_save.pack(side="right", padx=8, pady=14)

    def show_help(self, field):
        key = field["key"]
        current_value = self.get_widget_value(key)
        default = field.get("default", "")
        description = field.get("description", "Sem descrição disponível.")
        category = field.get("category", "Geral")
        field_type = field.get("type", "text")

        text = (
            f"{field['label']}\n"
            f"{'=' * 32}\n\n"
            f"Categoria: {category}\n"
            f"Tipo: {field_type}\n"
            f"Variável técnica: {key}\n\n"
            f"Descrição:\n{description}\n\n"
            f"Valor atual:\n{current_value}\n\n"
            f"Valor padrão:\n{default}\n"
        )

        self.help_textbox.configure(state="normal")
        self.help_textbox.delete("1.0", "end")
        self.help_textbox.insert("1.0", text)
        self.help_textbox.configure(state="disabled")

    def get_widget_value(self, key):
        item = self.fields.get(key)

        if not item:
            return ""

        if item["kind"] == "bool":
            return "True" if item["variable"].get() else "False"

        return item["widget"].get().strip()

    def empty_state(self):
        self.header()

        card = ctk.CTkFrame(self, fg_color="#151923", corner_radius=16)
        card.pack(fill="both", expand=True, padx=28, pady=12)

        label = ctk.CTkLabel(
            card,
            text="Nenhum PalWorldSettings.ini foi carregado ainda.",
            font=("Arial", 22, "bold"),
            text_color="white",
        )
        label.pack(anchor="w", padx=24, pady=(28, 8))

        desc = ctk.CTkLabel(
            card,
            text="Clique no botão abaixo e selecione a pasta raiz do seu servidor Palworld.",
            font=("Arial", 14),
            text_color="#9aa4b2",
        )
        desc.pack(anchor="w", padx=24, pady=(0, 20))

        btn = ctk.CTkButton(
            card,
            text="📁 Localizar Servidor",
            width=220,
            height=42,
            font=("Arial", 14, "bold"),
            command=self.app.localizar_servidor,
        )
        btn.pack(anchor="w", padx=24, pady=(0, 24))

    def error_state(self, message):
        self.header()

        card = ctk.CTkFrame(self, fg_color="#151923", corner_radius=16)
        card.pack(fill="both", expand=True, padx=28, pady=12)

        label = ctk.CTkLabel(
            card,
            text="Erro ao carregar o INI",
            font=("Arial", 22, "bold"),
            text_color="#f87171",
        )
        label.pack(anchor="w", padx=24, pady=(28, 8))

        desc = ctk.CTkLabel(
            card,
            text=message,
            font=("Arial", 14),
            text_color="#d1d5db",
            wraplength=850,
            justify="left",
        )
        desc.pack(anchor="w", padx=24, pady=(0, 24))

    def reload(self):
        self.build()
        self.set_status(f"{self.title}: configurações recarregadas")

    def save_changes(self):
        if not self.app.ini_path:
            messagebox.showwarning("Aviso", "Nenhum arquivo INI carregado.")
            return

        try:
            self.apply_fields_to_parser()
            backup_path = self.create_backup()
            self.parser.save(self.app.ini_path)
            self.set_status(f"{self.title}: configurações salvas")

            messagebox.showinfo(
                "Configurações salvas",
                f"Alterações aplicadas com sucesso!\n\nBackup criado:\n{backup_path}",
            )
        except Exception as erro:
            messagebox.showerror("Erro ao salvar", str(erro))

    def apply_fields_to_parser(self):
        for key, item in self.fields.items():
            field = item["field"]

            if item["kind"] == "bool":
                value = "True" if item["variable"].get() else "False"
                self.parser.set(key, value)
                continue

            value = item["widget"].get().strip()

            if field.get("quote", False):
                self.parser.set_text(key, value)
            else:
                self.parser.set(key, value)

    def create_backup(self):
        backup_dir = BACKUP_DIR
        backup_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        backup_name = f"PalWorldSettings_backup_{timestamp}.ini"
        backup_path = backup_dir / backup_name

        shutil.copy2(self.app.ini_path, backup_path)
        return backup_path

    def set_status(self, message):
        if hasattr(self.app, "status_text"):
            self.app.status_text.configure(text=f"PalForge 0.1.0  •  {message}")
