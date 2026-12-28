"""
=============================================
PalForge
Palworld Server Manager

Arquivo: ui_builder.py
Versão: 0.2.0
Autor: Bleidex Games & OpenAI
=============================================
"""

import customtkinter as ctk

from core.theme import FONT, c


class ConfigUIBuilder:
    def __init__(self, page, parser):
        self.page = page
        self.parser = parser

    def clean_value(self, key, default=""):
        value = self.parser.get(key, default)

        if value is None:
            value = ""

        value = str(value)

        if value.startswith('"') and value.endswith('"'):
            value = value[1:-1]

        return value

    def build_field(self, parent, field, row, column):
        key = field["key"]
        label = field["label"]
        field_type = field.get("type", "text")
        default = field.get("default", "")

        label_widget = ctk.CTkLabel(
            parent,
            text=label,
            font=(FONT, 13),
            text_color=c("text"),
        )
        label_widget.grid(row=row, column=column, sticky="w", padx=(18, 10), pady=8)

        label_widget.bind("<Enter>", lambda _e, f=field: self.page.show_help(f))
        label_widget.bind("<Button-1>", lambda _e, f=field: self.page.show_help(f))

        if field_type == "bool":
            return self._build_switch(parent, field, row, column + 1)

        if field_type == "select":
            return self._build_select(parent, field, row, column + 1)

        return self._build_entry(parent, field, row, column + 1, default)

    def _build_entry(self, parent, field, row, column, default):
        key = field["key"]
        field_type = field.get("type", "text")

        entry = ctk.CTkEntry(
            parent,
            height=34,
            show="*" if field_type == "password" else "",
        )
        entry.grid(row=row, column=column, sticky="ew", padx=(0, 18), pady=8)

        value = self.clean_value(key, default)
        entry.insert(0, value)

        entry.bind("<FocusIn>", lambda _e, f=field: self.page.show_help(f))
        entry.bind("<KeyRelease>", lambda _e, f=field: self.page.show_help(f))

        self.page.fields[key] = {
            "widget": entry,
            "field": field,
            "kind": "entry",
        }

        return entry

    def _build_select(self, parent, field, row, column):
        key = field["key"]
        options = field.get("options", [])
        default = field.get("default", options[0] if options else "")

        combo = ctk.CTkComboBox(
            parent,
            values=options,
            height=34,
            command=lambda _value, f=field: self.page.show_help(f),
        )
        combo.grid(row=row, column=column, sticky="ew", padx=(0, 18), pady=8)

        value = self.clean_value(key, default)
        combo.set(value if value in options else default)

        combo.bind("<FocusIn>", lambda _e, f=field: self.page.show_help(f))

        self.page.fields[key] = {
            "widget": combo,
            "field": field,
            "kind": "select",
        }

        return combo

    def _build_switch(self, parent, field, row, column):
        key = field["key"]
        raw_value = str(self.parser.get(key, field.get("default", False)))
        value = raw_value == "True" or raw_value is True

        var = ctk.BooleanVar(value=value)

        switch = ctk.CTkSwitch(
            parent,
            text="",
            variable=var,
            progress_color=c("button"),
            command=lambda f=field: self.page.show_help(f),
        )
        switch.grid(row=row, column=column, sticky="w", padx=(0, 18), pady=8)

        switch.bind("<Enter>", lambda _e, f=field: self.page.show_help(f))
        switch.bind("<Button-1>", lambda _e, f=field: self.page.show_help(f))

        self.page.fields[key] = {
            "widget": switch,
            "variable": var,
            "field": field,
            "kind": "bool",
        }

        return switch
