"""
=============================================
PalForge
Palworld Server Manager

Arquivo: ui_world.py
Versão: 0.2.0
Autor: Bleidex Games & OpenAI
=============================================
"""

from ui.ui_category_page import ConfigCategoryPage


class WorldPage(ConfigCategoryPage):
    def __init__(self, parent, app):
        super().__init__(
            parent=parent,
            app=app,
            category_name="Mundo",
            title="Mundo",
            subtitle="Ajuste tempo, autosave, itens no chão e eventos do mundo.",
        )
