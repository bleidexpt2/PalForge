"""
=============================================
PalForge
Palworld Server Manager

Arquivo: ui_server.py
Versão: 1.1.2
Autor: Bleidex Games & OpenAI
=============================================

Tela Servidor refatorada:
- abas internas;
- carregamento sob demanda;
- menos widgets simultâneos;
- Mundo e Pals permanecem dentro de Servidor, sem poluir o menu lateral.
"""

from tkinter import messagebox

import customtkinter as ctk

from core.backup_manager import criar_backup_ini
from core.config_schema import get_field
from core.parser_ini import PalworldConfigParser
from core.preferences_manager import carregar_preferencias
from core.process_manager import processo_rodando
from core.theme import FONT, c
from core.validator import validar_alteracoes


class ServerConfigPage(ctk.CTkFrame):
    TAB_ORDER = ("Geral", "Acesso", "Mundo", "Pals", "Rede")

    def __init__(self, parent, app):
        super().__init__(parent, fg_color=c("bg"), corner_radius=0)

        self.app = app
        self.parser = PalworldConfigParser()

        self.fields = {}
        self.boolean_fields = {}
        self.iniciais = {}

        self.loaded_tabs = set()
        self.tab_frames = {}
        self.current_tab = "Geral"

        self.pack(fill="both", expand=True)
        self.build()

    # =========================================================
    # Construção
    # =========================================================

    def build(self):
        self.clear()

        self.fields = {}
        self.boolean_fields = {}
        self.iniciais = {}
        self.loaded_tabs = set()
        self.tab_frames = {}

        if not self.app.ini_path:
            self.empty_state()
            return

        try:
            self.parser.load(self.app.ini_path)
        except Exception as erro:
            self.error_state(str(erro))
            return

        self.header()
        self.tab_bar()
        self.content_area()
        self.footer_buttons()

        self.show_tab("Geral")

    def clear(self):
        for widget in self.winfo_children():
            widget.destroy()

    def header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(22, 10))

        title = ctk.CTkLabel(
            header,
            text="🖥 Servidor",
            font=(FONT, 30, "bold"),
            text_color=c("text"),
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header,
            text="Configurações organizadas por categoria para uma interface mais leve.",
            font=(FONT, 14),
            text_color=c("muted"),
        )
        subtitle.pack(anchor="w", pady=(4, 0))

    def tab_bar(self):
        bar = ctk.CTkFrame(self, fg_color=c("card"), corner_radius=14)
        bar.pack(fill="x", padx=28, pady=(0, 12))

        self.tab_selector = ctk.CTkSegmentedButton(
            bar,
            values=list(self.TAB_ORDER),
            command=self.show_tab,
            height=40,
            selected_color=c("sidebar_active"),
            selected_hover_color=c("button_hover"),
            unselected_color=c("button_dark"),
            unselected_hover_color=c("button_dark_hover"),
            text_color=c("text"),
            font=(FONT, 13, "bold"),
        )
        self.tab_selector.pack(fill="x", padx=14, pady=14)
        self.tab_selector.set("Geral")

    def content_area(self):
        self.content_host = ctk.CTkFrame(
            self,
            fg_color="transparent",
            corner_radius=0,
        )
        self.content_host.pack(fill="both", expand=True, padx=28, pady=(0, 8))

    def footer_buttons(self):
        footer = ctk.CTkFrame(self, fg_color=c("card"), corner_radius=14)
        footer.pack(fill="x", padx=28, pady=(8, 18))

        info = ctk.CTkLabel(
            footer,
            text=f"Arquivo: {self.app.ini_path}",
            font=(FONT, 12),
            text_color=c("muted"),
            wraplength=650,
            justify="left",
        )
        info.pack(side="left", padx=18, pady=14)

        btn_reload = ctk.CTkButton(
            footer,
            text="🔄 Recarregar",
            width=130,
            height=38,
            fg_color=c("button_dark"),
            hover_color=c("button_dark_hover"),
            command=self.reload,
        )
        btn_reload.pack(side="right", padx=(8, 18), pady=14)

        btn_save = ctk.CTkButton(
            footer,
            text="💾 Aplicar Alterações",
            width=190,
            height=38,
            font=(FONT, 13, "bold"),
            fg_color=c("button"),
            hover_color=c("button_hover"),
            command=self.save_changes,
        )
        btn_save.pack(side="right", padx=8, pady=14)

    # =========================================================
    # Tabs com carregamento sob demanda
    # =========================================================

    def show_tab(self, tab_name):
        if tab_name not in self.TAB_ORDER:
            return

        for frame in self.tab_frames.values():
            frame.pack_forget()

        if tab_name not in self.loaded_tabs:
            frame = ctk.CTkScrollableFrame(
                self.content_host,
                fg_color="transparent",
                corner_radius=0,
            )
            self.tab_frames[tab_name] = frame
            self._build_tab(tab_name, frame)
            self.loaded_tabs.add(tab_name)

        frame = self.tab_frames[tab_name]
        frame.pack(fill="both", expand=True)
        self.current_tab = tab_name

        if hasattr(self, "tab_selector"):
            self.tab_selector.set(tab_name)

    def _build_tab(self, tab_name, frame):
        builders = {
            "Geral": self.build_tab_geral,
            "Acesso": self.build_tab_acesso,
            "Mundo": self.build_tab_mundo,
            "Pals": self.build_tab_pals,
            "Rede": self.build_tab_rede,
        }

        builder = builders.get(tab_name)
        if builder:
            builder(frame)

    def build_tab_geral(self, frame):
        section, row = self.make_section(
            frame,
            "Informações do Servidor",
            "Nome, descrição, jogadores e identidade do servidor.",
        )

        self.add_entry(section, "ServerName", "Nome do servidor", row, 0)
        self.add_entry(section, "ServerDescription", "Descrição", row, 2)
        self.add_entry(section, "ServerPlayerMaxNum", "Máx. jogadores", row + 1, 0)
        self.add_entry(section, "Region", "Região", row + 1, 2)
        self.add_switch(section, "bIsMultiplay", "Servidor multiplayer", row + 2, 0)
        self.add_switch(section, "bIsPvP", "Ativar PvP", row + 2, 2)

    def build_tab_acesso(self, frame):
        section, row = self.make_section(
            frame,
            "Acesso e Segurança",
            "Senhas e opções de autenticação.",
        )

        self.add_entry(section, "ServerPassword", "Senha do servidor", row, 0, password=True)
        self.add_entry(section, "AdminPassword", "Senha admin", row, 2, password=True)
        self.add_switch(section, "bUseAuth", "Usar autenticação", row + 1, 0)
        self.add_switch(section, "bShowPlayerList", "Mostrar lista de jogadores", row + 1, 2)
        self.add_switch(section, "bIsShowJoinLeftMessage", "Mostrar entrada/saída", row + 2, 0)
        self.add_switch(section, "bAllowClientMod", "Permitir mods no cliente", row + 2, 2)

    def build_tab_mundo(self, frame):
        section, row = self.make_section(
            frame,
            "Mundo",
            "Tempo, experiência, drops e regras gerais.",
        )

        self.add_entry(section, "DayTimeSpeedRate", "Velocidade do dia", row, 0)
        self.add_entry(section, "NightTimeSpeedRate", "Velocidade da noite", row, 2)
        self.add_entry(section, "ExpRate", "Taxa de experiência", row + 1, 0)
        self.add_entry(section, "CollectionDropRate", "Taxa de coleta", row + 1, 2)
        self.add_entry(section, "EnemyDropItemRate", "Drops de inimigos", row + 2, 0)
        self.add_entry(section, "DeathPenalty", "Penalidade ao morrer", row + 2, 2)
        self.add_switch(section, "bEnableFastTravel", "Ativar Fast Travel", row + 3, 0)
        self.add_switch(section, "bEnableInvaderEnemy", "Ativar invasões", row + 3, 2)

    def build_tab_pals(self, frame):
        section, row = self.make_section(
            frame,
            "Pals",
            "Captura, spawn, dano e reprodução.",
        )

        self.add_entry(section, "PalCaptureRate", "Taxa de captura", row, 0)
        self.add_entry(section, "PalSpawnNumRate", "Quantidade de spawn", row, 2)
        self.add_entry(section, "PalDamageRateAttack", "Dano causado", row + 1, 0)
        self.add_entry(section, "PalDamageRateDefense", "Dano recebido", row + 1, 2)
        self.add_entry(section, "PalStomachDecreaceRate", "Consumo de comida", row + 2, 0)
        self.add_entry(section, "PalStaminaDecreaceRate", "Consumo de stamina", row + 2, 2)
        self.add_entry(section, "PalEggDefaultHatchingTime", "Tempo de incubação", row + 3, 0)
        self.add_entry(section, "WorkSpeedRate", "Velocidade de trabalho", row + 3, 2)

    def build_tab_rede(self, frame):
        section, row = self.make_section(
            frame,
            "Rede, RCON e API",
            "Portas e administração remota.",
        )

        self.add_entry(section, "PublicIP", "IP público/Radmin", row, 0)
        self.add_entry(section, "PublicPort", "Porta pública", row, 2)
        self.add_switch(section, "RCONEnabled", "Ativar RCON", row + 1, 0)
        self.add_entry(section, "RCONPort", "Porta RCON", row + 1, 2)
        self.add_switch(section, "RESTAPIEnabled", "Ativar REST API", row + 2, 0)
        self.add_entry(section, "RESTAPIPort", "Porta REST API", row + 2, 2)

    # =========================================================
    # Estados
    # =========================================================

    def empty_state(self):
        self.header()

        card = ctk.CTkFrame(self, fg_color=c("card"), corner_radius=16)
        card.pack(fill="both", expand=True, padx=28, pady=12)

        ctk.CTkLabel(
            card,
            text="⚙ Configuração inicial do servidor",
            font=(FONT, 24, "bold"),
            text_color=c("text"),
        ).pack(anchor="w", padx=28, pady=(28, 8))

        ctk.CTkLabel(
            card,
            text=(
                "O PalForge ainda não encontrou uma configuração pronta. "
                "Você não precisa procurar nenhum arquivo manualmente."
            ),
            font=(FONT, 14),
            text_color=c("muted"),
            wraplength=900,
            justify="left",
        ).pack(anchor="w", padx=28, pady=(0, 22))

        steps = ctk.CTkFrame(card, fg_color=c("bg"), corner_radius=14)
        steps.pack(fill="x", padx=28, pady=(0, 22))

        for number, title, description in (
            ("1", "Inicie o servidor uma vez", "Use o botão Iniciar no Dashboard e aguarde a inicialização."),
            ("2", "Feche o servidor", "Pare o servidor pelo Dashboard antes de criar a configuração."),
            ("3", "Crie a configuração inicial", "O PalForge criará e carregará o PalWorldSettings.ini automaticamente."),
        ):
            row = ctk.CTkFrame(steps, fg_color="transparent")
            row.pack(fill="x", padx=18, pady=10)

            badge = ctk.CTkLabel(
                row,
                text=number,
                width=34,
                height=34,
                corner_radius=17,
                fg_color=c("sidebar_active"),
                text_color=c("cyan"),
                font=(FONT, 15, "bold"),
            )
            badge.pack(side="left", padx=(0, 12))

            text_box = ctk.CTkFrame(row, fg_color="transparent")
            text_box.pack(side="left", fill="x", expand=True)

            ctk.CTkLabel(
                text_box,
                text=title,
                font=(FONT, 15, "bold"),
                text_color=c("text"),
            ).pack(anchor="w")

            ctk.CTkLabel(
                text_box,
                text=description,
                font=(FONT, 12),
                text_color=c("muted"),
            ).pack(anchor="w", pady=(2, 0))

        buttons = ctk.CTkFrame(card, fg_color="transparent")
        buttons.pack(anchor="w", padx=28, pady=(0, 28))

        create_button = ctk.CTkButton(
            buttons,
            text="⚙ Criar Configuração Inicial",
            width=250,
            height=44,
            font=(FONT, 14, "bold"),
            fg_color=c("button"),
            hover_color=c("button_hover"),
            command=self.app.criar_configuracao_inicial,
        )
        create_button.pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            buttons,
            text="📁 Localizar Servidor",
            width=190,
            height=44,
            fg_color=c("button_dark"),
            hover_color=c("button_dark_hover"),
            command=self.app.localizar_servidor,
        ).pack(side="left", padx=(0, 10))

        if hasattr(self.app, "selecionar_ini_manual"):
            ctk.CTkButton(
                buttons,
                text="📄 Selecionar Manualmente",
                width=210,
                height=44,
                fg_color=c("button_dark"),
                hover_color=c("button_dark_hover"),
                command=self.app.selecionar_ini_manual,
            ).pack(side="left")

        if not getattr(self.app, "server_path", None):
            create_button.configure(state="disabled")
            ctk.CTkLabel(
                card,
                text="Primeiro localize ou instale o servidor para liberar a criação automática.",
                font=(FONT, 12),
                text_color=c("yellow"),
            ).pack(anchor="w", padx=28, pady=(0, 24))

    def error_state(self, message):
        self.header()

        card = ctk.CTkFrame(self, fg_color=c("card"), corner_radius=16)
        card.pack(fill="both", expand=True, padx=28, pady=12)

        ctk.CTkLabel(
            card,
            text="Erro ao carregar o INI",
            font=(FONT, 22, "bold"),
            text_color=c("red"),
        ).pack(anchor="w", padx=24, pady=(28, 8))

        ctk.CTkLabel(
            card,
            text=message,
            font=(FONT, 14),
            text_color=c("text"),
            wraplength=850,
            justify="left",
        ).pack(anchor="w", padx=24, pady=(0, 24))

    # =========================================================
    # Componentes
    # =========================================================

    def make_section(self, parent, title, subtitle=None):
        section = ctk.CTkFrame(parent, fg_color=c("card"), corner_radius=16)
        section.pack(fill="x", pady=8)

        ctk.CTkLabel(
            section,
            text=title,
            font=(FONT, 20, "bold"),
            text_color=c("text"),
        ).grid(row=0, column=0, columnspan=4, sticky="w", padx=22, pady=(18, 2))

        if subtitle:
            ctk.CTkLabel(
                section,
                text=subtitle,
                font=(FONT, 12),
                text_color=c("muted"),
            ).grid(row=1, column=0, columnspan=4, sticky="w", padx=22, pady=(0, 12))
            start_row = 2
        else:
            start_row = 1

        section.grid_columnconfigure(0, weight=0)
        section.grid_columnconfigure(1, weight=1)
        section.grid_columnconfigure(2, weight=0)
        section.grid_columnconfigure(3, weight=1)

        return section, start_row

    def add_entry(self, parent, key, label, row, column, password=False):
        ctk.CTkLabel(
            parent,
            text=label,
            font=(FONT, 13),
            text_color=c("text"),
        ).grid(row=row, column=column, sticky="w", padx=(22, 10), pady=8)

        entry = ctk.CTkEntry(
            parent,
            width=250,
            height=36,
            show="*" if password else "",
        )
        entry.grid(row=row, column=column + 1, sticky="ew", padx=(0, 22), pady=8)
        self.iniciais[key] = str(self.get_clean_value(key))
        entry.insert(0, self.iniciais[key])

        self.fields[key] = entry

    def add_switch(self, parent, key, label, row, column):
        var = ctk.BooleanVar(
            value=str(self.get_clean_value(key)).lower() == "true"
        )
        self.iniciais[key] = var.get()

        ctk.CTkSwitch(
            parent,
            text=label,
            variable=var,
            font=(FONT, 13),
            text_color=c("text"),
            progress_color=c("button"),
        ).grid(
            row=row,
            column=column,
            columnspan=2,
            sticky="w",
            padx=22,
            pady=8,
        )

        self.boolean_fields[key] = var

    def get_clean_value(self, key):
        # Opção ausente no INI: mostra o padrão do jogo.
        value = self.parser.get(key, (get_field(key) or {}).get("default", ""))

        if isinstance(value, str) and value.startswith('"') and value.endswith('"'):
            return value[1:-1]

        return value

    # =========================================================
    # Salvar / recarregar
    # =========================================================

    def reload(self):
        self.build()
        self.set_status("Configurações recarregadas do INI")

    def save_changes(self):
        ini = self.app.ini_path

        if not ini:
            messagebox.showwarning("Aviso", "Nenhum arquivo INI carregado.")
            return

        # Só o que o usuário mudou é validado e gravado.
        textos = {
            key: entry.get().strip()
            for key, entry in self.fields.items()
            if entry.get().strip() != self.iniciais[key]
        }
        chaves = {
            key: var.get()
            for key, var in self.boolean_fields.items()
            if var.get() != self.iniciais[key]
        }

        for entry in self.fields.values():
            entry.configure(border_color=c("border"))

        if not textos and not chaves:
            messagebox.showinfo("Configurações", "Nenhuma alteração para salvar.")
            return

        try:
            self.parser.load(ini)
            valores, erros = validar_alteracoes(textos, self.parser.config)

            if erros:
                for key in erros:
                    self.fields[key].configure(border_color=c("red"))
                messagebox.showwarning(
                    "Confira os campos em vermelho",
                    "\n".join(f"• {erro}" for erro in dict.fromkeys(erros.values()))
                    + "\n\nNada foi salvo.",
                )
                return

            for key, valor in valores.items():
                if (get_field(key) or {}).get("quote"):
                    self.parser.set_text(key, valor)
                else:
                    self.parser.set(key, valor)

            for key, ligado in chaves.items():
                self.parser.set(key, "True" if ligado else "False")

            backup = None
            if carregar_preferencias()["auto_backup_before_save"]:
                backup = criar_backup_ini(ini)

            self.parser.save(ini)
        except (OSError, ValueError) as erro:
            messagebox.showerror("Erro ao salvar", str(erro))
            return

        for key, valor in valores.items():
            self.fields[key].delete(0, "end")
            self.fields[key].insert(0, valor)
            self.iniciais[key] = valor
        self.iniciais.update(chaves)

        self.set_status("Configurações salvas com sucesso")
        mensagem = "Alterações aplicadas com sucesso!"
        if processo_rodando():
            mensagem += "\n\nReinicie o servidor para que elas passem a valer."
        if backup:
            mensagem += f"\n\nBackup criado:\n{backup}"
        messagebox.showinfo("Configurações salvas", mensagem)

    def set_status(self, message):
        self.app.set_status(message)
