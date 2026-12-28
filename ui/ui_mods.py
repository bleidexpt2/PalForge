"""
PalForge - Tela de Mods
Versão otimizada: lista virtual com ttk.Treeview, sem criar um card por mod.
"""

import os
import shutil
import subprocess
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

import customtkinter as ctk

from core.theme import FONT, c


IGNORAR_PAKS = {
    "Pal-WindowsServer.pak",
    "Pal-Windows.pak",
    "pakchunk0-Windows.pak",
    "pakchunk1-Windows.pak",
    "pakchunk2-Windows.pak",
    "pakchunk3-Windows.pak",
}


class ModsPage(ctk.CTkFrame):
    """Gerencia mods .pak usando uma lista nativa e leve."""

    def __init__(self, parent, app):
        super().__init__(parent, fg_color=c("bg"), corner_radius=0)
        self.app = app
        self._item_paths: dict[str, Path] = {}
        self._loaded_once = False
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

        self._configurar_estilo_treeview()

        table_host = ctk.CTkFrame(table_card, fg_color="transparent")
        table_host.pack(fill="both", expand=True, padx=12, pady=12)
        table_host.grid_rowconfigure(0, weight=1)
        table_host.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            table_host,
            columns=("nome", "status", "tamanho", "pasta"),
            show="headings",
            selectmode="browse",
            style="PalForge.Treeview",
        )
        self.tree.heading("nome", text="Mod")
        self.tree.heading("status", text="Status")
        self.tree.heading("tamanho", text="Tamanho")
        self.tree.heading("pasta", text="Local")
        self.tree.column("nome", width=360, minwidth=180, anchor="w")
        self.tree.column("status", width=100, minwidth=90, anchor="center", stretch=False)
        self.tree.column("tamanho", width=100, minwidth=90, anchor="e", stretch=False)
        self.tree.column("pasta", width=520, minwidth=220, anchor="w")
        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ctk.CTkScrollbar(table_host, orientation="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.bind("<Double-1>", lambda _event: self.alternar_selecionado())
        self.tree.bind("<Delete>", lambda _event: self.remover_selecionado())

        menu = ctk.CTkFrame(table_card, fg_color="transparent")
        menu.pack(fill="x", padx=12, pady=(0, 12))
        ctk.CTkButton(
            menu, text="🗑 Remover selecionado", width=180,
            fg_color=c("red_dark"), hover_color=c("red_hover"),
            command=self.remover_selecionado,
        ).pack(side="right")

    def _configurar_estilo_treeview(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(
            "PalForge.Treeview",
            background=c("card"),
            fieldbackground=c("card"),
            foreground=c("text"),
            rowheight=34,
            borderwidth=0,
            bordercolor=c("card"),
            lightcolor=c("card"),
            darkcolor=c("card"),
            font=(FONT, 11),
        )
        style.configure(
            "PalForge.Treeview.Heading",
            background=c("button_dark"),
            foreground=c("text"),
            relief="flat",
            font=(FONT, 11, "bold"),
        )
        style.map(
            "PalForge.Treeview",
            background=[("selected", c("sidebar_active"))],
            foreground=[("selected", c("text"))],
        )
        self.option_add("*Treeview.style", "PalForge.Treeview")
        self.option_add("*Treeview.Heading.style", "PalForge.Treeview.Heading")

    def on_show(self):
        # Atualiza ao entrar, mas sem recriar nenhum widget.
        self.carregar_mods()
        self._loaded_once = True

    def on_hide(self):
        pass

    def obter_pasta_mods(self) -> Path | None:
        mods_path = None
        if hasattr(self.app, "server_manager"):
            try:
                mods_path = self.app.server_manager.get_mods_path()
            except Exception:
                mods_path = None
        if not mods_path and getattr(self.app, "mods_path", None):
            mods_path = self.app.mods_path
        return Path(mods_path) if mods_path else None

    def obter_pasta_disabled(self) -> Path | None:
        mods_path = self.obter_pasta_mods()
        if not mods_path:
            return None
        disabled = mods_path.parent / "DisabledMods"
        disabled.mkdir(parents=True, exist_ok=True)
        return disabled

    def listar_mods_ativos(self):
        folder = self.obter_pasta_mods()
        if not folder or not folder.exists():
            return []
        return sorted((p for p in folder.glob("*.pak") if p.name not in IGNORAR_PAKS), key=lambda p: p.name.lower())

    def listar_mods_inativos(self):
        folder = self.obter_pasta_disabled()
        if not folder or not folder.exists():
            return []
        return sorted((p for p in folder.glob("*.pak") if p.name not in IGNORAR_PAKS), key=lambda p: p.name.lower())

    def carregar_mods(self):
        selected_path = self._selected_path()
        for item in self.tree.get_children():
            self.tree.delete(item)
        self._item_paths.clear()

        mods_path = self.obter_pasta_mods()
        if not mods_path:
            self.info_label.configure(text="Nenhum servidor carregado.")
            return

        mods_path.mkdir(parents=True, exist_ok=True)
        ativos = self.listar_mods_ativos()
        inativos = self.listar_mods_inativos()
        self.info_label.configure(
            text=f"Pasta: {mods_path}  •  {len(ativos)} ativo(s)  •  {len(inativos)} inativo(s)"
        )

        to_reselect = None
        for path, active in [(p, True) for p in ativos] + [(p, False) for p in inativos]:
            size_mb = path.stat().st_size / (1024 * 1024)
            item = self.tree.insert(
                "", "end",
                values=(path.name, "Ativo" if active else "Inativo", f"{size_mb:.2f} MB", str(path.parent)),
                tags=("active" if active else "inactive",),
            )
            self._item_paths[item] = path
            if selected_path and path == selected_path:
                to_reselect = item

        self.tree.tag_configure("active", foreground=c("green"))
        self.tree.tag_configure("inactive", foreground=c("red"))
        if to_reselect:
            self.tree.selection_set(to_reselect)
            self.tree.see(to_reselect)

    def _selected_path(self) -> Path | None:
        selection = self.tree.selection() if hasattr(self, "tree") else ()
        return self._item_paths.get(selection[0]) if selection else None

    def importar_mod(self):
        mods_path = self.obter_pasta_mods()
        if not mods_path:
            messagebox.showwarning("Nenhum servidor", "Carregue um servidor antes de importar mods.")
            return
        arquivo = filedialog.askopenfilename(
            title="Selecione o arquivo .pak do mod",
            filetypes=[("Palworld Mod", "*.pak"), ("Todos os arquivos", "*.*")],
        )
        if not arquivo:
            return
        origem = Path(arquivo)
        destino = mods_path / origem.name
        if origem.name in IGNORAR_PAKS:
            messagebox.showwarning("Arquivo ignorado", "Esse parece ser um arquivo base do jogo, não um mod.")
            return
        if destino.exists() and not messagebox.askyesno("Mod já existe", f"O mod {origem.name} já existe. Deseja substituir?"):
            return
        try:
            mods_path.mkdir(parents=True, exist_ok=True)
            shutil.copy2(origem, destino)
            self.carregar_mods()
            messagebox.showinfo("Mod importado", f"Mod importado com sucesso:\n{destino.name}")
        except Exception as erro:
            messagebox.showerror("Erro", str(erro))

    def alternar_selecionado(self):
        path = self._selected_path()
        if not path:
            messagebox.showinfo("Mods", "Selecione um mod na lista.")
            return
        mods_path = self.obter_pasta_mods()
        disabled = self.obter_pasta_disabled()
        if not mods_path or not disabled:
            return
        try:
            if path.parent == mods_path:
                destino = disabled / path.name
            else:
                destino = mods_path / path.name
            if destino.exists():
                if not messagebox.askyesno("Substituir mod", f"{destino.name} já existe no destino. Substituir?"):
                    return
                destino.unlink()
            shutil.move(str(path), str(destino))
            self.carregar_mods()
        except Exception as erro:
            messagebox.showerror("Erro ao alterar mod", str(erro))

    def remover_selecionado(self):
        path = self._selected_path()
        if not path:
            messagebox.showinfo("Mods", "Selecione um mod na lista.")
            return
        if not messagebox.askyesno("Remover mod", f"Remover definitivamente o mod?\n\n{path.name}"):
            return
        try:
            path.unlink()
            self.carregar_mods()
        except Exception as erro:
            messagebox.showerror("Erro ao remover", str(erro))

    def abrir_pasta_mods(self):
        mods_path = self.obter_pasta_mods()
        if not mods_path:
            messagebox.showwarning("Nenhum servidor", "Carregue um servidor antes de abrir a pasta de mods.")
            return
        mods_path.mkdir(parents=True, exist_ok=True)
        if os.name == "nt":
            os.startfile(mods_path)
        else:
            subprocess.Popen(["xdg-open", str(mods_path)])
