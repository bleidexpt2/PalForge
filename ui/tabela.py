"""PalForge - tabela no tema do programa."""

from tkinter import TclError, ttk

import customtkinter as ctk

from core.theme import FONT, c


def criar_tabela(parent, colunas):
    """
    colunas: [(id, título, largura, alinhamento, estica)].
    O parent precisa ter a linha 0 e a coluna 0 com peso.
    """

    estilo = ttk.Style(parent)
    try:
        estilo.theme_use("clam")
    except TclError:
        pass

    # O ttk não acompanha a escala do Windows sozinho.
    escala = ctk.ScalingTracker.get_window_scaling(parent.winfo_toplevel())

    estilo.configure(
        "PalForge.Treeview", background=c("card"), fieldbackground=c("card"),
        foreground=c("text"), rowheight=int(34 * escala), borderwidth=0,
        bordercolor=c("card"), lightcolor=c("card"), darkcolor=c("card"),
        font=(FONT, -int(14 * escala)),
    )
    estilo.configure(
        "PalForge.Treeview.Heading", background=c("button_dark"), foreground=c("text"),
        relief="flat", font=(FONT, -int(14 * escala), "bold"),
    )
    estilo.map("PalForge.Treeview.Heading", background=[("active", c("button_dark_hover"))])
    estilo.map(
        "PalForge.Treeview",
        background=[("selected", c("sidebar_active"))],
        foreground=[("selected", c("text"))],
    )

    tabela = ttk.Treeview(
        parent, columns=[coluna[0] for coluna in colunas], show="headings",
        selectmode="browse", style="PalForge.Treeview",
    )

    for chave, titulo, largura, alinhamento, estica in colunas:
        tabela.heading(chave, text=titulo, anchor=alinhamento)
        tabela.column(
            chave, width=int(largura * escala), minwidth=int(80 * escala),
            anchor=alinhamento, stretch=estica,
        )

    tabela.grid(row=0, column=0, sticky="nsew")
    barra = ctk.CTkScrollbar(parent, orientation="vertical", command=tabela.yview)
    barra.grid(row=0, column=1, sticky="ns")
    tabela.configure(yscrollcommand=barra.set)

    return tabela
