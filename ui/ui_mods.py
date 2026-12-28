"""
PalForge - Tela de Mods
Versão otimizada: lista virtual com ttk.Treeview, sem criar um card por mod.
"""

import os
import shutil
import subprocess
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from core.mods_manager import (
    alternar_mod,
    importar_mod,
    listar_mods,
    migrar_desativados_antigos,
    pasta_importacao,
    remover_mod,
)
from core.process_manager import processo_rodando
from core.theme import FONT, c
from ui.tabela import criar_tabela


class ModsPage(ctk.CTkFrame):
    """Gerencia mods .pak usando uma lista nativa e leve."""

    def __init__(self, parent, app):
        super().__init__(parent, fg_color=c("bg"), corner_radius=0)
        self.app = app
        self._mods = {}
        self.criar_interface()

    def criar_interface(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(22, 12))

        ctk.CTkLabel(
            header,
            text="📦 Mods",
            font=(FONT, 30, "bold"),
            text_color=c("text"),
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Gerencie os arquivos .pak instalados no servidor.",
            font=(FONT, 14),
            text_color=c("muted"),
        ).pack(anchor="w", pady=(4, 0))

        toolbar = ctk.CTkFrame(self, fg_color=c("card"), corner_radius=14)
        toolbar.pack(fill="x", padx=28, pady=(0, 12))

        ctk.CTkButton(
            toolbar, text="➕ Importar .pak", width=155, height=38,
            command=self.importar_mod,
        ).pack(side="left", padx=(14, 8), pady=14)

        ctk.CTkButton(
            toolbar, text="🔄 Atualizar", width=125, height=38,
            fg_color=c("button_dark"), hover_color=c("button_dark_hover"),
            command=self.carregar_mods,
        ).pack(side="left", padx=8, pady=14)

        ctk.CTkButton(
            toolbar, text="📂 Abrir pasta", width=140, height=38,
            fg_color=c("button_dark"), hover_color=c("button_dark_hover"),
            command=self.abrir_pasta_mods,
        ).pack(side="left", padx=8, pady=14)

        self.btn_toggle = ctk.CTkButton(
            toolbar, text="Ativar/Desativar", width=150, height=38,
            command=self.alternar_selecionado,
        )
        self.btn_toggle.pack(side="right", padx=(8, 14), pady=14)

        self.info_label = ctk.CTkLabel(
            self, text="", font=(FONT, 12), text_color=c("muted"),
            anchor="w",
        )
        self.info_label.pack(fill="x", padx=30, pady=(0, 8))

        table_card = ctk.CTkFrame(self, fg_color=c("card"), corner_radius=14)
        table_card.pack(fill="both", expand=True, padx=28, pady=(0, 18))

        table_host = ctk.CTkFrame(table_card, fg_color="transparent")
        table_host.pack(fill="both", expand=True, padx=12, pady=12)
        table_host.grid_rowconfigure(0, weight=1)
        table_host.grid_columnconfigure(0, weight=1)

        self.tree = criar_tabela(table_host, (
            ("nome", "Mod", 360, "w", True),
            ("status", "Status", 100, "w", False),
            ("tamanho", "Tamanho", 110, "w", False),
            ("pasta", "Local", 420, "w", True),
        ))
        self.tree.tag_configure("active", foreground=c("green"))
        self.tree.tag_configure("inactive", foreground=c("red"))

        self.tree.bind("<Double-1>", lambda _event: self.alternar_selecionado())
        self.tree.bind("<Delete>", lambda _event: self.remover_selecionado())

        menu = ctk.CTkFrame(table_card, fg_color="transparent")
        menu.pack(fill="x", padx=12, pady=(0, 12))
        ctk.CTkButton(
            menu, text="🗑 Remover selecionado", width=180,
            fg_color=c("red_dark"), hover_color=c("red_hover"),
            command=self.remover_selecionado,
        ).pack(side="right")

    def on_show(self):
        self.carregar_mods()

    def carregar_mods(self):
        servidor = self.app.server_path
        anterior = self._selecionado()
        self.tree.delete(*self.tree.get_children())
        self._mods.clear()

        if not servidor:
            self.info_label.configure(text="Nenhum servidor carregado.")
            return

        try:
            movidos = migrar_desativados_antigos(servidor)
            if movidos:
                self.app.registrar_atividade(
                    f"{movidos} arquivo(s) de mods desativados foram movidos para fora de Paks."
                )
        except OSError:
            pass  # Em uso pelo servidor: tenta de novo na próxima vez.

        mods = listar_mods(servidor)
        ativos = sum(mod.ativo for mod in mods)
        self.info_label.configure(text=f"{ativos} ativo(s)  •  {len(mods) - ativos} inativo(s)")

        for mod in mods:
            tamanho = sum(arquivo.stat().st_size for arquivo in mod.arquivos()) / (1024 * 1024)
            item = self.tree.insert(
                "", "end",
                values=(
                    mod.nome, "Ativo" if mod.ativo else "Inativo",
                    f"{tamanho:.2f} MB", str(mod.caminho.parent),
                ),
                tags=("active" if mod.ativo else "inactive",),
            )
            self._mods[item] = mod

            if anterior and (mod.origem, mod.relativo) == (anterior.origem, anterior.relativo):
                self.tree.selection_set(item)
                self.tree.see(item)

    def _selecionado(self):
        selecao = self.tree.selection()
        return self._mods.get(selecao[0]) if selecao else None

    def _pode_alterar(self):
        if not self.app.server_path:
            messagebox.showwarning("Nenhum servidor", "Carregue um servidor primeiro.")
            return False

        if processo_rodando():
            messagebox.showwarning("Servidor ligado", "Pare o servidor antes de mexer nos mods.")
            return False

        return True

    def importar_mod(self):
        if not self._pode_alterar():
            return

        arquivo = filedialog.askopenfilename(
            title="Selecione o arquivo .pak do mod", filetypes=[("Palworld Mod", "*.pak")],
        )

        if not arquivo:
            return

        servidor = self.app.server_path
        nome = Path(arquivo).name
        existe = any(mod.nome.lower() == nome.lower() for mod in listar_mods(servidor) if mod.ativo)

        if existe and not messagebox.askyesno("Mod já existe", f"O mod {nome} já existe. Deseja substituir?"):
            return

        try:
            importar_mod(arquivo, servidor)
        except (OSError, ValueError, shutil.Error) as erro:
            messagebox.showerror("Erro ao importar", str(erro))
            return

        self.carregar_mods()
        messagebox.showinfo("Mod importado", f"Mod importado com sucesso:\n{nome}")

    def alternar_selecionado(self):
        mod = self._selecionado()

        if not mod:
            messagebox.showinfo("Mods", "Selecione um mod na lista.")
            return

        if self._pode_alterar():
            try:
                alternar_mod(self.app.server_path, mod)
            except OSError as erro:
                messagebox.showerror("Erro ao alterar mod", str(erro))
            self.carregar_mods()

    def remover_selecionado(self):
        mod = self._selecionado()

        if not mod:
            messagebox.showinfo("Mods", "Selecione um mod na lista.")
            return

        if self._pode_alterar() and messagebox.askyesno(
            "Remover mod", f"Remover definitivamente o mod?\n\n{mod.nome}"
        ):
            try:
                remover_mod(mod)
            except OSError as erro:
                messagebox.showerror("Erro ao remover", str(erro))
            self.carregar_mods()

    def abrir_pasta_mods(self):
        if not self.app.server_path:
            messagebox.showwarning("Nenhum servidor", "Carregue um servidor primeiro.")
            return

        pasta = pasta_importacao(self.app.server_path)
        pasta.mkdir(parents=True, exist_ok=True)

        if os.name == "nt":
            os.startfile(pasta)
        else:
            subprocess.Popen(["xdg-open", str(pasta)])
