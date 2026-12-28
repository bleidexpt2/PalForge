"""
=============================================
PalForge
Palworld Server Manager

Arquivo: ui_backup.py
Versão: 0.2.0
Autor: Bleidex Games & OpenAI
=============================================
"""

import threading
from tkinter import messagebox
import customtkinter as ctk

from core.theme import FONT, c

from core.process_manager import processo_rodando
from core.rest_api import RestApiError, api_do_ini
from core.world_backup import (
    criar_backup_mundo,
    listar_backups_mundo,
    mundo_ativo_ausente,
    restaurar_backup_mundo,
)
from core.backup_manager import (
    criar_backup_ini,
    listar_backups,
    restaurar_backup,
    excluir_backup,
    formatar_tamanho,
    formatar_data,
)


class BackupPage(ctk.CTkFrame):
    MUNDO = "🌍 Mundo"
    CONFIG = "📄 Configurações"

    def __init__(self, parent, app):
        super().__init__(parent, fg_color=c("bg"), corner_radius=0)

        self.app = app
        self.tipo = self.MUNDO
        self.ocupado = False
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
            text="💾 Backups",
            font=(FONT, 30, "bold"),
            text_color=c("text"),
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header,
            text="Proteja o mundo dos jogadores e as configurações do servidor.",
            font=(FONT, 14),
            text_color=c("muted"),
        )
        subtitle.pack(anchor="w", pady=(4, 0))

    def toolbar(self):
        bar = ctk.CTkFrame(self, fg_color=c("card"), corner_radius=14)
        bar.pack(fill="x", padx=28, pady=(0, 12))

        selector = ctk.CTkSegmentedButton(
            bar,
            values=[self.MUNDO, self.CONFIG],
            command=self.trocar_tipo,
            height=40,
            font=(FONT, 13, "bold"),
        )
        selector.set(self.tipo)
        selector.pack(side="left", padx=16, pady=12)

        self.btn_create = ctk.CTkButton(
            bar,
            text="💾 Criar Backup Agora",
            width=190,
            height=40,
            font=(FONT, 13, "bold"),
            fg_color=c("gold"),
            hover_color=c("gold_hover"),
            text_color=c("on_gold"),
            command=self.criar_backup,
        )
        self.btn_create.pack(side="left", padx=(0, 12), pady=12)

        btn_refresh = ctk.CTkButton(
            bar,
            text="🔄 Atualizar Lista",
            width=150,
            height=40,
            fg_color=c("button_dark"),
            hover_color=c("button_dark_hover"),
            command=self.refresh,
        )
        btn_refresh.pack(side="left", padx=(0, 12), pady=12)

        total = len(self.listar())
        self.total_label = ctk.CTkLabel(
            bar,
            text=f"{total} backup(s)",
            text_color=c("muted"),
            font=(FONT, 12),
        )
        self.total_label.pack(side="right", padx=16)

    def backup_list(self):
        self.list_frame = ctk.CTkScrollableFrame(
            self,
            fg_color=c("card"),
            corner_radius=16,
        )
        self.list_frame.pack(fill="both", expand=True, padx=28, pady=(0, 18))

        self.render_backups()

    def render_backups(self):
        for widget in self.list_frame.winfo_children():
            widget.destroy()

        backups = self.listar()

        if not backups:
            empty = ctk.CTkLabel(
                self.list_frame,
                text="Nenhum backup encontrado ainda.",
                font=(FONT, 20, "bold"),
                text_color=c("text"),
            )
            empty.pack(pady=50)
            return

        for backup in backups:
            self.backup_card(backup)

    def backup_card(self, backup):
        card = ctk.CTkFrame(
            self.list_frame,
            fg_color=c("card_alt"),
            corner_radius=14,
        )
        card.pack(fill="x", padx=12, pady=8)

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True, padx=18, pady=14)

        name = ctk.CTkLabel(
            info,
            text=backup.name,
            font=(FONT, 15, "bold"),
            text_color=c("text"),
        )
        name.pack(anchor="w")

        details = ctk.CTkLabel(
            info,
            text=f"Data: {formatar_data(backup)}   •   Tamanho: {formatar_tamanho(backup)}",
            font=(FONT, 12),
            text_color=c("muted"),
        )
        details.pack(anchor="w", pady=(4, 0))

        btn_delete = ctk.CTkButton(
            card,
            text="🗑 Excluir",
            width=100,
            height=34,
            fg_color=c("red_dark"),
            hover_color=c("red_hover"),
            command=lambda b=backup: self.excluir(b),
        )
        btn_delete.pack(side="right", padx=(6, 14), pady=14)

        btn_restore = ctk.CTkButton(
            card,
            text="♻ Restaurar",
            width=120,
            height=34,
            fg_color=c("button_dark"),
            hover_color=c("button_dark_hover"),
            command=lambda b=backup: self.restaurar(b),
        )
        btn_restore.pack(side="right", padx=6, pady=14)

    def on_show(self):
        if not self.ocupado:
            self.refresh()

    def listar(self):
        return listar_backups_mundo() if self.tipo == self.MUNDO else listar_backups()

    def trocar_tipo(self, tipo):
        if self.ocupado:
            # Volta o seletor: a lista não pode mudar durante a operação.
            messagebox.showinfo("Backups", "Aguarde o backup atual terminar.")
        else:
            self.tipo = tipo

        self.after(0, self.refresh)

    # ---------------- Mundo ----------------

    def executar(self, status, tarefa, ao_concluir):
        """Roda a tarefa em segundo plano, um backup por vez."""

        if self.ocupado or self.app.operacao:
            messagebox.showinfo("Backups", "Aguarde a operação atual terminar.")
            return

        self.ocupado = True
        self.app.operacao = status
        self.app.set_status(f"{status}...")
        self.btn_create.configure(state="disabled", text="Aguarde...")

        def finalizar(resultado, erro):
            self.ocupado = False
            self.app.operacao = None

            if erro:
                self.app.set_status("A operação falhou")
                messagebox.showerror("Backup do mundo", str(erro))
            else:
                ao_concluir(resultado)

            if self.winfo_exists():
                self.refresh()

        def trabalho():
            resultado = erro = None
            try:
                resultado = tarefa()
            except Exception as falha:
                erro = falha
            self.app.after(0, lambda: finalizar(resultado, erro))

        threading.Thread(target=trabalho, daemon=True).start()

    def criar_backup_do_mundo(self):
        servidor = self.app.server_path
        ini = self.app.ini_path

        if not servidor:
            messagebox.showwarning("Nenhum servidor", "Localize primeiro a pasta do servidor.")
            return

        def tarefa():
            aviso = ""
            if processo_rodando():
                try:
                    api = api_do_ini(ini)
                    if api is None:
                        raise RestApiError
                    api.salvar_mundo()
                except RestApiError:
                    aviso = (
                        "\n\nAtenção: o servidor está ligado e não foi possível pedir para ele "
                        "salvar antes. O backup tem o último salvamento automático."
                    )
            return criar_backup_mundo(servidor), aviso

        def concluir(resultado):
            arquivo, aviso = resultado
            self.app.set_status("Backup do mundo criado")
            messagebox.showinfo("Backup criado", f"Mundo salvo em:\n\n{arquivo}{aviso}")

        self.executar("Criando backup do mundo", tarefa, concluir)

    def restaurar_mundo(self, backup):
        servidor = self.app.server_path

        if not servidor:
            messagebox.showwarning("Nenhum servidor", "Localize primeiro a pasta do servidor.")
            return

        if not messagebox.askyesno(
            "Restaurar mundo",
            f"Substituir o mundo de \"{servidor.name}\" por este backup?\n\n{backup.name}\n\n"
            "O progresso feito depois dele será desfeito. Antes da troca, o PalForge "
            "guarda um backup do mundo atual.",
        ):
            return

        def concluir(seguranca):
            texto = "Mundo restaurado com sucesso."
            if seguranca:
                texto += f"\n\nO mundo anterior foi guardado em:\n{seguranca.name}"
            if mundo_ativo_ausente(servidor):
                texto += (
                    "\n\nAtenção: este servidor está configurado para outro mundo. Ajuste "
                    "DedicatedServerName no GameUserSettings.ini, ou ele criará um mundo novo."
                )
            self.app.set_status("Mundo restaurado")
            messagebox.showinfo("Mundo restaurado", texto)

        self.executar(
            "Restaurando mundo", lambda: restaurar_backup_mundo(backup, servidor), concluir
        )

    # ---------------- Configurações (INI) ----------------

    def criar_backup(self):
        if self.tipo == self.MUNDO:
            self.criar_backup_do_mundo()
            return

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
        if self.tipo == self.MUNDO:
            self.restaurar_mundo(backup)
            return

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
            # A tela Servidor precisa reler o INI, senão desfaria a restauração.
            self.app.descartar_pagina("server")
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
        self.app.set_status(message)
