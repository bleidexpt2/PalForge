"""
=============================================
PalForge
Palworld Server Manager

Arquivo: ui_backup.py
Versão: 0.2.0
Autor: Bleidex Games & OpenAI
=============================================
"""

from tkinter import messagebox
import customtkinter as ctk

from core.backup_manager import (
    criar_backup_ini,
    listar_backups,
    restaurar_backup,
    excluir_backup,
    formatar_tamanho,
    formatar_data,
)


class BackupPage(ctk.CTkFrame):
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="#0f1117", corner_radius=0)

        self.app = app
        self.pack(fill="both", expand=True)

        self.build()

    def build(self):
        self.header()
        self.toolbar()
        self.backup_list()

    def header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(22, 10))

        title = ctk.CTkLabel(
            header,
            text="Backups",
            font=("Arial", 30, "bold"),
            text_color="white",
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header,
            text="Crie, restaure e gerencie backups do PalWorldSettings.ini.",
            font=("Arial", 14),
            text_color="#9aa4b2",
        )
        subtitle.pack(anchor="w", pady=(4, 0))

    def toolbar(self):
        bar = ctk.CTkFrame(self, fg_color="#151923", corner_radius=14)
        bar.pack(fill="x", padx=28, pady=(0, 12))

        btn_create = ctk.CTkButton(
            bar,
            text="💾 Criar Backup Agora",
            width=190,
            height=40,
            font=("Arial", 13, "bold"),
            command=self.criar_backup,
        )
        btn_create.pack(side="left", padx=16, pady=12)

        btn_refresh = ctk.CTkButton(
            bar,
            text="🔄 Atualizar Lista",
            width=150,
            height=40,
            fg_color="#374151",
            hover_color="#4b5563",
            command=self.refresh,
        )
        btn_refresh.pack(side="left", padx=(0, 12), pady=12)

        total = len(listar_backups())
        self.total_label = ctk.CTkLabel(
            bar,
            text=f"{total} backups encontrados",
            text_color="#9aa4b2",
            font=("Arial", 12),
        )
        self.total_label.pack(side="right", padx=16)

    def backup_list(self):
        self.list_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="#151923",
            corner_radius=16,
        )
        self.list_frame.pack(fill="both", expand=True, padx=28, pady=(0, 18))

        self.render_backups()

    def render_backups(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        backups = listar_backups()

        if not backups:
            empty = ctk.CTkLabel(
                self.list_frame,
                text="Nenhum backup encontrado ainda.",
                font=("Arial", 20, "bold"),
                text_color="white",
            )
            empty.pack(pady=50)
            return

        for backup in backups:
            self.backup_card(backup)

    def backup_card(self, backup):
        card = ctk.CTkFrame(
            self.list_frame,
            fg_color="#1b2130",
            corner_radius=14,
        )
        card.pack(fill="x", padx=12, pady=8)

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True, padx=18, pady=14)

        name = ctk.CTkLabel(
            info,
            text=backup.name,
            font=("Arial", 15, "bold"),
            text_color="white",
        )
        name.pack(anchor="w")

        details = ctk.CTkLabel(
            info,
            text=f"Data: {formatar_data(backup)}   •   Tamanho: {formatar_tamanho(backup)}",
            font=("Arial", 12),
            text_color="#9aa4b2",
        )
        details.pack(anchor="w", pady=(4, 0))

        btn_delete = ctk.CTkButton(
            card,
            text="🗑 Excluir",
            width=100,
            height=34,
            fg_color="#7f1d1d",
            hover_color="#991b1b",
            command=lambda b=backup: self.excluir(b),
        )
        btn_delete.pack(side="right", padx=(6, 14), pady=14)

        btn_restore = ctk.CTkButton(
            card,
            text="♻ Restaurar",
            width=120,
            height=34,
            fg_color="#374151",
            hover_color="#4b5563",
            command=lambda b=backup: self.restaurar(b),
        )
        btn_restore.pack(side="right", padx=6, pady=14)

    def criar_backup(self):
        if not self.app.ini_path:
            messagebox.showwarning(
                "Nenhum INI carregado",
                "Localize primeiro a pasta do servidor."
            )
            return

        try:
            backup = criar_backup_ini(self.app.ini_path)
            self.set_status("Backup criado com sucesso")
            messagebox.showinfo(
                "Backup criado",
                f"Backup criado com sucesso:\n\n{backup}"
            )
            self.refresh()
        except Exception as erro:
            messagebox.showerror("Erro ao criar backup", str(erro))

    def restaurar(self, backup):
        if not self.app.ini_path:
            messagebox.showwarning(
                "Nenhum INI carregado",
                "Localize primeiro a pasta do servidor."
            )
            return

        confirmar = messagebox.askyesno(
            "Restaurar backup",
            "Tem certeza que deseja restaurar este backup?\n\n"
            "O PalWorldSettings.ini atual será substituído."
        )

        if not confirmar:
            return

        try:
            restaurar_backup(backup, self.app.ini_path)
            self.set_status("Backup restaurado com sucesso")
            messagebox.showinfo(
                "Backup restaurado",
                "Backup restaurado com sucesso."
            )
        except Exception as erro:
            messagebox.showerror("Erro ao restaurar", str(erro))

    def excluir(self, backup):
        confirmar = messagebox.askyesno(
            "Excluir backup",
            f"Tem certeza que deseja excluir este backup?\n\n{backup.name}"
        )

        if not confirmar:
            return

        try:
            excluir_backup(backup)
            self.set_status("Backup excluído")
            self.refresh()
        except Exception as erro:
            messagebox.showerror("Erro ao excluir", str(erro))

    def refresh(self):
        for widget in self.winfo_children():
            widget.destroy()

        self.build()

    def set_status(self, message):
        if hasattr(self.app, "status_text"):
            self.app.status_text.configure(text=f"PalForge 0.1.0  •  {message}")
