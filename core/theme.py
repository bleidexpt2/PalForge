"""
PalForge visual theme
"""

COLORS = {
    "bg": "#071018",
    "sidebar": "#050b13",
    "sidebar_hover": "#0f2a36",
    "sidebar_active": "#083d4c",
    "topbar": "#08111d",
    "card": "#0d1724",
    "text": "#f8fafc",
    "muted": "#9fb3c8",
    "cyan": "#22d3ee",
    "green": "#22c55e",
    "yellow": "#facc15",
    "red": "#ef4444",
    "red_dark": "#7f1d1d",
    "button": "#0f76a8",
    "button_hover": "#1594c8",
    "button_dark": "#253449",
    "button_dark_hover": "#33445c",
}

def c(name):
    return COLORS.get(name, name)
