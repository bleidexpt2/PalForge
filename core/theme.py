"""
PalForge visual theme: noite no arquipélago, com ciano, verde e dourado.
"""

FONT = "Segoe UI"

COLORS = {
    "bg": "#0a1822",
    "sidebar": "#07121a",
    "sidebar_hover": "#12303f",
    "sidebar_active": "#12475c",
    "card": "#10242f",
    "card_alt": "#17323f",
    "border": "#1f4354",
    "text": "#f2fbff",
    "muted": "#93b4c3",
    "cyan": "#58d8ff",
    "green": "#6fdc8c",
    "yellow": "#ffc53d",
    "red": "#ff7b72",
    "red_dark": "#8c2f33",
    "red_hover": "#a93c40",
    "gold": "#ffc53d",
    "gold_hover": "#ffd772",
    "on_gold": "#2b1d00",
    "button": "#1480ae",
    "button_hover": "#1b9bd0",
    "button_dark": "#1f3f4f",
    "button_dark_hover": "#2a5367",
}


def c(name):
    return COLORS.get(name, name)


def aplicar_tema(ctk):
    """Aplica as cores do PalForge aos widgets que não definem cor própria."""

    tema = ctk.ThemeManager.theme

    ajustes = {
        "CTkButton": {"fg_color": "button", "hover_color": "button_hover", "text_color": "text",
                      "text_color_disabled": "muted"},
        "CTkEntry": {"fg_color": "bg", "border_color": "border", "text_color": "text",
                     "placeholder_text_color": "muted"},
        "CTkComboBox": {"fg_color": "bg", "border_color": "border", "button_color": "border",
                        "button_hover_color": "button_dark_hover", "text_color": "text"},
        "CTkSwitch": {"fg_color": "button_dark", "progress_color": "cyan", "text_color": "text"},
        "CTkSegmentedButton": {"fg_color": "bg", "selected_color": "button",
                               "selected_hover_color": "button_hover", "unselected_color": "bg",
                               "unselected_hover_color": "sidebar_hover", "text_color": "text"},
        "CTkScrollbar": {"button_color": "button_dark", "button_hover_color": "button_dark_hover"},
        "DropdownMenu": {"fg_color": "card", "hover_color": "button_dark", "text_color": "text"},
    }

    for widget, cores in ajustes.items():
        for chave, cor in cores.items():
            tema[widget][chave] = [c(cor), c(cor)]

    tema["CTkFont"]["family"] = FONT
