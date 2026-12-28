"""
=============================================
PalForge
Palworld Server Manager

Arquivo: ui_pals.py
Versão: 0.2.0
Autor: Bleidex Games & OpenAI
=============================================
"""

from ui.ui_category_page import ConfigCategoryPage


class PalsPage(ConfigCategoryPage):
    def __init__(self, parent, app):
        super().__init__(
            parent=parent,
            app=app,
            category_name="Pals",
            title="Pals",
            subtitle="Configure dano, fome, stamina, regeneração e opções dos Pals.",
        )
