"""
=============================================
PalForge
Palworld Server Manager

Arquivo: ui_main.py
Versão: 0.1.0
Autor: Bleidex Games & OpenAI
=============================================
"""

import customtkinter as ctk
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox
from pathlib import Path
from ui.ui_dashboard import DashboardPage
from core.version import APP_NAME, APP_SUBTITLE, VERSION, AUTHOR
from core.settings_manager import obter_server_path, salvar_server_path
from ui.ui_server import ServerConfigPage
from ui.ui_mods import ModsPage
from ui.ui_backup import BackupPage
from ui.ui_logs import LogsPage
from ui.ui_players import PlayersPage
from ui.ui_settings import SettingsPage
from core.auto_backup import backup_devido, fazer_backup
from core.paths import ASSETS_DIR
from core.preferences_manager import carregar_preferencias
from core.theme import FONT, aplicar_tema, c

DEFAULT_PALWORLD_SETTINGS_CONTENT = '[/Script/Pal.PalGameWorldSettings]\nOptionSettings=(Difficulty=None,RandomizerType=None,RandomizerSeed="",bIsRandomizerPalLevelRandom=False,DayTimeSpeedRate=1.000000,NightTimeSpeedRate=1.000000,ExpRate=1.000000,PalCaptureRate=1.000000,PalSpawnNumRate=1.000000,PalDamageRateAttack=1.000000,PalDamageRateDefense=1.000000,PlayerDamageRateAttack=1.000000,PlayerDamageRateDefense=1.000000,PlayerStomachDecreaceRate=1.000000,PlayerStaminaDecreaceRate=1.000000,PlayerAutoHPRegeneRate=1.000000,PlayerAutoHpRegeneRateInSleep=1.000000,PalStomachDecreaceRate=1.000000,PalStaminaDecreaceRate=1.000000,PalAutoHPRegeneRate=1.000000,PalAutoHpRegeneRateInSleep=1.000000,BuildObjectHpRate=1.000000,BuildObjectDamageRate=1.000000,BuildObjectDeteriorationDamageRate=1.000000,CollectionDropRate=1.000000,CollectionObjectHpRate=1.000000,CollectionObjectRespawnSpeedRate=1.000000,EnemyDropItemRate=1.000000,DeathPenalty=All,bEnablePlayerToPlayerDamage=False,bEnableFriendlyFire=False,bEnableInvaderEnemy=True,bActiveUNKO=False,bEnableAimAssistPad=True,bEnableAimAssistKeyboard=False,DropItemMaxNum=3000,DropItemMaxNum_UNKO=100,BaseCampMaxNum=128,BaseCampWorkerMaxNum=15,DropItemAliveMaxHours=1.000000,bAutoResetGuildNoOnlinePlayers=False,AutoResetGuildTimeNoOnlinePlayers=72.000000,GuildPlayerMaxNum=20,BaseCampMaxNumInGuild=4,PalEggDefaultHatchingTime=72.000000,WorkSpeedRate=1.000000,AutoSaveSpan=30.000000,bIsMultiplay=False,bIsPvP=False,bHardcore=False,bPalLost=False,bCharacterRecreateInHardcore=False,bCanPickupOtherGuildDeathPenaltyDrop=False,bEnableNonLoginPenalty=True,bEnableFastTravel=True,bEnableFastTravelOnlyBaseCamp=False,bIsStartLocationSelectByMap=True,bExistPlayerAfterLogout=False,bEnableDefenseOtherGuildPlayer=False,bInvisibleOtherGuildBaseCampAreaFX=False,bBuildAreaLimit=False,ItemWeightRate=1.000000,CoopPlayerMaxNum=4,ServerPlayerMaxNum=32,ServerName="Default Palworld Server",ServerDescription="",AdminPassword="",ServerPassword="",bAllowClientMod=True,PublicPort=8211,PublicIP="",RCONEnabled=False,RCONPort=25575,Region="",bUseAuth=True,BanListURL="https://b.palworldgame.com/api/banlist.txt",RESTAPIEnabled=False,RESTAPIPort=8212,bShowPlayerList=False,ChatPostLimitPerMinute=30,CrossplayPlatforms=(Steam,Xbox,PS5,Mac),bIsUseBackupSaveData=True,LogFormatType=Text,bIsShowJoinLeftMessage=True,SupplyDropSpan=180,EnablePredatorBossPal=True,MaxBuildingLimitNum=0,ServerReplicatePawnCullDistance=15000.000000,bAllowGlobalPalboxExport=True,bAllowGlobalPalboxImport=False,EquipmentDurabilityDamageRate=1.000000,ItemContainerForceMarkDirtyInterval=1.000000,ItemCorruptionMultiplier=1.000000,DenyTechnologyList=,GuildRejoinCooldownMinutes=0,BlockRespawnTime=5.000000,RespawnPenaltyDurationThreshold=0.000000,RespawnPenaltyTimeScale=2.000000,bDisplayPvPItemNumOnWorldMap_BaseCamp=False,bDisplayPvPItemNumOnWorldMap_Player=False,AdditionalDropItemWhenPlayerKillingInPvPMode="PlayerDropItem",AdditionalDropItemNumWhenPlayerKillingInPvPMode=1,bAdditionalDropItemWhenPlayerKillingInPvPMode=False,bAllowEnhanceStat_Health=True,bAllowEnhanceStat_Attack=True,bAllowEnhanceStat_Stamina=True,bAllowEnhanceStat_Weight=True,bAllowEnhanceStat_WorkSpeed=True)\n'

class PalworldServerManager(ctk.CTk):
    INTERVALO_BACKUP_MS = 60_000
    ESPERA_APOS_FALHA_S = 15 * 60

    def __init__(self):
        super().__init__()

        self.title(f"{APP_NAME} - {APP_SUBTITLE}")
        self.geometry("1500x850")
        self.minsize(1200, 720)

        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")
        aplicar_tema(ctk)

        try:
            self.iconbitmap(str(ASSETS_DIR / "palforge.ico"))
        except tk.TclError:
            pass

        # Nome da operação longa em andamento (backup, atualização...), se houver.
        self.operacao = None
        self.protocol("WM_DELETE_WINDOW", self.ao_fechar)

        self.active_page = None
        self.sidebar_buttons = {}
        self.current_page_widget = None
        self.page_cache = {}
        
        from core.server_manager import ServerManager
        self.server_manager = ServerManager()

        self.server_path = None
        self.ini_path = None
        self.mods_path = None

        self.create_layout()
        self.carregar_ultimo_servidor()
        self.show_page("dashboard")

        self.verificando_backup = False
        self.proxima_tentativa_backup = 0.0
        self.after(self.INTERVALO_BACKUP_MS, self.verificar_backup_automatico)

    # =========================================================
    # Layout principal
    # =========================================================

    def create_layout(self):
        self.configure(fg_color=c("bg"))

        self.root_frame = ctk.CTkFrame(self, fg_color=c("bg"), corner_radius=0)
        self.root_frame.pack(fill="both", expand=True)

        # A barra de status entra primeiro para nunca ser cortada.
        self.create_statusbar()
        self.create_body()

    def create_body(self):
        self.body = ctk.CTkFrame(self.root_frame, fg_color=c("bg"), corner_radius=0)
        self.body.pack(fill="both", expand=True)

        self.create_sidebar()
        self.create_content_area()

    def create_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self.body,
            width=230,
            fg_color=c("sidebar"),
            corner_radius=0,
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=16, pady=(20, 18))

        try:
            self.logo_image = tk.PhotoImage(master=self, file=str(ASSETS_DIR / "logo.png"))
            tk.Label(brand, image=self.logo_image, bg=c("sidebar"), bd=0).pack(side="left", padx=(0, 10))
        except tk.TclError:
            pass

        names = ctk.CTkFrame(brand, fg_color="transparent")
        names.pack(side="left")

        ctk.CTkLabel(
            names, text=APP_NAME, font=(FONT, 22, "bold"), text_color=c("text"), height=26,
        ).pack(anchor="w")
        ctk.CTkLabel(
            names, text="Servidor Palworld", font=(FONT, 12), text_color=c("cyan"), height=18,
        ).pack(anchor="w")

        buttons = [
            ("dashboard", "🏠", "Dashboard"),
            ("server", "🖥", "Servidor"),
            ("players", "👥", "Jogadores"),
            ("mods", "📦", "Mods"),
            ("backups", "💾", "Backups"),
            ("logs", "📜", "Logs"),
            ("settings", "⚙", "Configurações"),
        ]

        for page_id, icon, label in buttons:
            btn = ctk.CTkButton(
                self.sidebar,
                text=f"{icon}   {label}",
                width=204,
                height=44,
                font=(FONT, 15, "bold"),
                anchor="w",
                fg_color="transparent",
                hover_color=c("sidebar_hover"),
                text_color=c("text"),
                corner_radius=12,
                command=lambda p=page_id: self.show_page(p),
            )
            btn.pack(pady=5, padx=12)
            self.sidebar_buttons[page_id] = btn

        spacer = ctk.CTkFrame(self.sidebar, fg_color="transparent", height=1)
        spacer.pack(fill="both", expand=True)

        footer = ctk.CTkFrame(self.sidebar, fg_color=c("card"), corner_radius=14)
        footer.pack(fill="x", padx=12, pady=14)

        ctk.CTkLabel(
            footer, text="SERVIDOR", font=(FONT, 11, "bold"), text_color=c("muted"), height=16,
        ).pack(anchor="w", padx=14, pady=(12, 2))

        self.server_status = ctk.CTkLabel(
            footer,
            text="Nenhum servidor carregado",
            font=(FONT, 13, "bold"),
            text_color=c("muted"),
            justify="left",
            wraplength=172,
        )
        self.server_status.pack(anchor="w", padx=14, pady=(0, 12))

    def create_content_area(self):
        self.content = ctk.CTkFrame(self.body, fg_color=c("bg"), corner_radius=0)
        self.content.pack(side="right", fill="both", expand=True)

    def create_statusbar(self):
        self.statusbar = ctk.CTkFrame(
            self.root_frame,
            height=32,
            fg_color=c("card"),
            corner_radius=0,
        )
        self.statusbar.pack(side="bottom", fill="x")
        self.statusbar.pack_propagate(False)

        self.status_text = ctk.CTkLabel(
            self.statusbar,
            text=f"{APP_NAME} {VERSION}  •  Pronto",
            font=(FONT, 12),
            text_color=c("muted"),
        )
        self.status_text.pack(side="left", padx=14)

        self.author_text = ctk.CTkLabel(
            self.statusbar,
            text=f"por {AUTHOR}",
            font=(FONT, 12),
            text_color=c("muted"),
        )
        self.author_text.pack(side="right", padx=14)

    def registrar_atividade(self, mensagem):
        dashboard = self.page_cache.get("dashboard")
        if dashboard is not None and dashboard.winfo_exists():
            dashboard.log(mensagem)

    def verificar_backup_automatico(self):
        """Roda a cada minuto; o trabalho pesado fica em outra thread."""

        self.after(self.INTERVALO_BACKUP_MS, self.verificar_backup_automatico)

        preferencias = carregar_preferencias()
        servidor, ini = self.server_path, self.ini_path

        if (
            not preferencias["world_backup_enabled"]
            or not servidor
            or self.operacao
            or self.verificando_backup
            or time.monotonic() < self.proxima_tentativa_backup
        ):
            return

        self.verificando_backup = True

        def verificar():
            devido = False
            try:
                devido = backup_devido(servidor, preferencias["world_backup_hours"])
            except OSError:
                pass
            self.after(0, lambda: iniciar(devido))

        def iniciar(devido):
            self.verificando_backup = False

            # Outra operação pode ter começado durante a verificação.
            if devido and not self.operacao:
                self.operacao = "Backup automático do mundo"
                self.set_status("Backup automático do mundo...")
                threading.Thread(target=copiar, daemon=True).start()

        def copiar():
            try:
                arquivo = fazer_backup(servidor, ini, preferencias["world_backup_limit"])
                mensagem, falhou = f"Backup automático do mundo: {arquivo.name}", False
            except Exception as erro:
                mensagem, falhou = f"O backup automático falhou: {erro}", True
            self.after(0, lambda: concluir(mensagem, falhou))

        def concluir(mensagem, falhou):
            self.operacao = None
            if falhou:
                self.proxima_tentativa_backup = time.monotonic() + self.ESPERA_APOS_FALHA_S
            self.registrar_atividade(mensagem)
            self.set_status(mensagem)

        threading.Thread(target=verificar, daemon=True).start()

    def ao_fechar(self):
        if self.operacao and not messagebox.askyesno(
            "Operação em andamento",
            f"{self.operacao}: ainda não terminou.\n\nFechar agora vai interromper. Fechar mesmo assim?",
        ):
            return

        self.destroy()

    def set_status(self, message):
        self.status_text.configure(text=f"{APP_NAME} {VERSION}  •  {message}")

    # =========================================================
    # Navegação
    # =========================================================

    def clear_content(self):
        """
        Esconde a página atual sem destruí-la.
        Assim as telas pesadas não são reconstruídas em toda troca.
        """

        page = self.current_page_widget

        if page is not None:
            try:
                if hasattr(page, "on_hide"):
                    page.on_hide()
            except Exception:
                pass

            try:
                page.pack_forget()
            except Exception:
                pass

        self.current_page_widget = None

    def set_active_button(self, page_id):
        for key, button in self.sidebar_buttons.items():
            if key == page_id:
                button.configure(
                    fg_color=c("sidebar_active"),
                    text_color=c("cyan"),
                )
            else:
                button.configure(
                    fg_color="transparent",
                    text_color=c("text"),
                )

    def _create_page(self, page_id):
        factories = {
            "dashboard": DashboardPage,
            "server": ServerConfigPage,
            "players": PlayersPage,
            "mods": ModsPage,
            "backups": BackupPage,
            "logs": LogsPage,
            "settings": SettingsPage,
        }

        page_class = factories.get(page_id)

        if page_class is None:
            return None

        return page_class(self.content, self)

    def show_page(self, page_id):
        """
        Cria cada página apenas uma vez e depois só alterna visibilidade.
        """

        if self.active_page == page_id and self.current_page_widget is not None:
            return

        self.clear_content()
        self.active_page = page_id
        self.set_active_button(page_id)

        page = self.page_cache.get(page_id)

        if page is None or not page.winfo_exists():
            page = self._create_page(page_id)

            if page is None:
                self.page_placeholder(page_id)
                return

            self.page_cache[page_id] = page

        page.pack(fill="both", expand=True)
        page.lift()
        self.current_page_widget = page

        try:
            if hasattr(page, "on_show"):
                page.on_show()
        except Exception:
            pass

    def invalidar_paginas_do_servidor(self):
        """
        Remove do cache somente telas que dependem dos dados do servidor.
        Use quando trocar de instalação/INI.
        """

        for page_id in ("server", "players", "mods", "backups", "logs"):
            self.descartar_pagina(page_id)

    def descartar_pagina(self, page_id):
        page = self.page_cache.pop(page_id, None)

        if page is None:
            return

        try:
            if page is self.current_page_widget:
                self.current_page_widget = None
            page.destroy()
        except Exception:
            pass

    # =========================================================
    # Utilidades visuais
    # =========================================================

    def page_header(self, title, subtitle):
        header = ctk.CTkFrame(self.content, fg_color="transparent")
        header.pack(fill="x", padx=28, pady=(26, 14))

        label_title = ctk.CTkLabel(
            header,
            text=title,
            font=(FONT, 30, "bold"),
            text_color=c("text"),
        )
        label_title.pack(anchor="w")

        label_subtitle = ctk.CTkLabel(
            header,
            text=subtitle,
            font=(FONT, 14),
            text_color=c("muted"),
        )
        label_subtitle.pack(anchor="w", pady=(4, 0))

    def page_placeholder(self, page_id=None):
        titles = {
            "backups": "Backups",
            "logs": "Logs",
        }

        title = titles.get(page_id, "Em desenvolvimento")
        self.page_header(title, "Módulo reservado para uma próxima atualização.")

        card = ctk.CTkFrame(self.content, fg_color=c("card"), corner_radius=16)
        card.pack(fill="both", expand=True, padx=28, pady=12)

        label = ctk.CTkLabel(
            card,
            text="🚧 Em desenvolvimento",
            font=(FONT, 26, "bold"),
            text_color=c("text"),
        )
        label.pack(expand=True)

    # =========================================================
    # Localização do servidor
    # =========================================================

    def localizar_servidor(self):
        caminho = filedialog.askdirectory(
            title="Selecione a pasta raiz do servidor Palworld"
        )

        if not caminho:
            return

        server_path = Path(caminho)
        self.carregar_servidor(server_path, salvar=True, mostrar_mensagem=True)

    def carregar_ultimo_servidor(self):
        if not carregar_preferencias()["open_last_server"]:
            return

        caminho_salvo = obter_server_path()

        if not caminho_salvo:
            return

        server_path = Path(caminho_salvo)

        if server_path.exists():
            self.carregar_servidor(server_path, salvar=False, mostrar_mensagem=False)
        else:
            self.status_text.configure(
                text=f"{APP_NAME} {VERSION}  •  Servidor salvo não foi encontrado"
            )

    def recarregar_servidor(self):
        if not self.server_path:
            messagebox.showwarning(
                "Nenhum servidor",
                "Nenhum servidor foi carregado ainda. Clique em Localizar Servidor."
            )
            return

        self.carregar_servidor(self.server_path, salvar=False, mostrar_mensagem=True)

    def carregar_servidor(self, server_path: Path, salvar: bool = True, mostrar_mensagem: bool = True):
        server_path = self.detectar_raiz_servidor(server_path)

        self.server_path = server_path
        self.ini_path = self.encontrar_ini(server_path)
        self.mods_path = self.encontrar_pasta_mods(server_path)

        if salvar:
            salvar_server_path(server_path)

        if self.ini_path:
            self.server_status.configure(
                text=server_path.name,
                text_color=c("green"),
            )
            self.status_text.configure(
                text=f"{APP_NAME} {VERSION}  •  Servidor localizado com sucesso"
            )

            if mostrar_mensagem:
                messagebox.showinfo(
                    "Servidor localizado",
                    f"Servidor carregado com sucesso!\n\nINI encontrado:\n{self.ini_path}"
                )
        else:
            self.server_status.configure(
                text=f"{server_path.name} (sem INI)",
                text_color=c("yellow"),
            )
            self.status_text.configure(
                text=f"{APP_NAME} {VERSION}  •  INI não encontrado"
            )

            if mostrar_mensagem:
                checks = self.validar_raiz_servidor(server_path)

                if checks.get("palserver_exe") and checks.get("pasta_pal"):
                    messagebox.showwarning(
                        "Primeira execução necessária",
                        "O servidor foi localizado, mas o PalWorldSettings.ini ainda não existe.\n\n"
                        "Inicie o servidor uma vez pelo Dashboard.\n"
                        "Depois que o Palworld criar a pasta Saved/Config, clique em Recarregar."
                    )
                else:
                    messagebox.showwarning(
                        "Servidor inválido",
                        "Não encontrei uma instalação válida do Palworld Dedicated Server nessa pasta.\n\n"
                        "Selecione a pasta que contém o PalServer.exe."
                    )

        self.invalidar_paginas_do_servidor()

        dashboard = self.page_cache.get("dashboard")
        if dashboard is not None and hasattr(dashboard, "refresh_page"):
            dashboard.refresh_page()

        if self.active_page != "dashboard":
            self.show_page(self.active_page)




    def criar_configuracao_inicial(self):
        """Cria automaticamente a configuração após a primeira execução do servidor."""
        if not self.server_path:
            messagebox.showwarning(
                "Servidor não localizado",
                "Primeiro clique em Localizar Servidor e selecione a pasta que contém o PalServer.exe.",
            )
            return

        server_path = self.detectar_raiz_servidor(Path(self.server_path))
        checks = self.validar_raiz_servidor(server_path)

        if not checks.get("palserver_exe") or not checks.get("pasta_pal"):
            messagebox.showerror(
                "Servidor inválido",
                "A pasta selecionada não parece ser uma instalação válida do Palworld Dedicated Server.\n\n"
                "Selecione a pasta que contém o PalServer.exe.",
            )
            return

        try:
            from core.process_manager import processo_rodando
            if processo_rodando():
                messagebox.showwarning(
                    "Servidor ainda está ligado",
                    "Pare o servidor pelo Dashboard antes de criar a configuração inicial.",
                )
                return
        except Exception:
            pass

        saved_config = server_path / "Pal" / "Saved" / "Config"
        if not saved_config.exists():
            messagebox.showwarning(
                "Primeira execução necessária",
                "O servidor ainda não criou a pasta Saved/Config.\n\n"
                "1. Inicie o servidor pelo Dashboard.\n"
                "2. Aguarde alguns segundos.\n"
                "3. Pare o servidor.\n"
                "4. Clique novamente em Criar Configuração Inicial.",
            )
            return

        try:
            destino = self.preparar_ini_inicial(server_path)
        except Exception as erro:
            messagebox.showerror("Erro ao criar configuração", str(erro))
            return

        if not destino:
            messagebox.showerror(
                "Não foi possível criar",
                "O arquivo DefaultPalWorldSettings.ini não foi encontrado ou não possui uma configuração válida.\n\n"
                "Use Atualizar/Validar no instalador do servidor e tente novamente.",
            )
            return

        self.server_path = server_path
        self.ini_path = Path(destino)
        self.mods_path = self.encontrar_pasta_mods(server_path)
        salvar_server_path(server_path)

        self.server_status.configure(
            text=server_path.name,
            text_color=c("green"),
        )
        self.status_text.configure(
            text=f"{APP_NAME} {VERSION}  •  Configuração inicial criada"
        )

        self.invalidar_paginas_do_servidor()

        messagebox.showinfo(
            "Configuração criada",
            "Configuração inicial criada e carregada com sucesso!\n\n"
            "Agora você já pode editar as opções do servidor no PalForge.",
        )

        self.active_page = None
        self.show_page("server")

    def preencher_ini_padrao(self, ini_path=None):
        """
        Preenche o PalWorldSettings.ini real com uma configuração padrão funcional.
        Usado quando o servidor cria o arquivo vazio na primeira execução.
        """

        if ini_path:
            destino = Path(ini_path)
        elif getattr(self, "ini_path", None):
            destino = Path(self.ini_path)
        elif getattr(self, "server_path", None):
            destino = Path(self.server_path) / "Pal" / "Saved" / "Config" / "WindowsServer" / "PalWorldSettings.ini"
        else:
            messagebox.showwarning(
                "Nenhum servidor",
                "Selecione primeiro a pasta do servidor ou o PalWorldSettings.ini."
            )
            return None

        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(DEFAULT_PALWORLD_SETTINGS_CONTENT, encoding="utf-8")

        self.ini_path = destino

        if getattr(self, "server_path", None):
            self.mods_path = self.encontrar_pasta_mods(self.server_path)

        self.status_text.configure(
            text=f"{APP_NAME} {VERSION}  •  PalWorldSettings.ini preparado"
        )

        messagebox.showinfo(
            "INI preparado",
            f"PalWorldSettings.ini preenchido com configuração padrão:\n\n{destino}"
        )

        self.invalidar_paginas_do_servidor()

        if self.active_page:
            pagina_atual = self.active_page
            self.active_page = None
            self.show_page(pagina_atual)

        return destino

    def selecionar_ini_manual(self):
        caminho = filedialog.askopenfilename(
            title="Selecione o PalWorldSettings.ini",
            filetypes=[
                ("PalWorldSettings.ini", "PalWorldSettings.ini"),
                ("Arquivos INI", "*.ini"),
                ("Todos os arquivos", "*.*"),
            ],
        )

        if not caminho:
            return

        ini_path = Path(caminho)

        if ini_path.name != "PalWorldSettings.ini":
            messagebox.showwarning(
                "Arquivo inválido",
                "Selecione o arquivo PalWorldSettings.ini real do servidor."
            )
            return

        try:
            conteudo = ini_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as erro:
            messagebox.showerror("Erro ao ler INI", str(erro))
            return

        if "OptionSettings" not in conteudo:
            confirmar = messagebox.askyesno(
                "INI vazio ou sem OptionSettings",
                "Este PalWorldSettings.ini está vazio ou não possui OptionSettings.\n\n"
                "Deseja que o PalForge preencha este arquivo com uma configuração padrão funcional?"
            )

            if confirmar:
                self.preencher_ini_padrao(ini_path)
                conteudo = ini_path.read_text(encoding="utf-8", errors="ignore")
            else:
                return

        # Tenta descobrir a raiz voltando a partir de:
        # Pal/Saved/Config/WindowsServer/PalWorldSettings.ini
        server_path = None

        partes = ini_path.parts
        if "Pal" in partes:
            pal_index = len(partes) - 1 - list(reversed(partes)).index("Pal")
            server_path = Path(*partes[:pal_index])

        if not server_path or not server_path.exists():
            server_path = ini_path.parent

        self.server_path = self.detectar_raiz_servidor(server_path)
        self.ini_path = ini_path
        self.mods_path = self.encontrar_pasta_mods(self.server_path)

        salvar_server_path(self.server_path)

        self.server_status.configure(
            text=self.server_path.name,
            text_color=c("green"),
        )

        self.status_text.configure(
            text=f"{APP_NAME} {VERSION}  •  INI selecionado manualmente"
        )

        messagebox.showinfo(
            "INI carregado",
            f"PalWorldSettings.ini carregado com sucesso:\n\n{self.ini_path}"
        )

        self.invalidar_paginas_do_servidor()

        if self.active_page:
            pagina_atual = self.active_page
            self.active_page = None
            self.show_page(pagina_atual)

    def detectar_raiz_servidor(self, caminho: Path):
        """
        Detecta a raiz real do servidor Palworld.
        A raiz válida é a pasta que contém PalServer.exe.
        """

        caminho = Path(caminho)

        candidatos = [
            caminho,
            caminho / "PalServer",
            caminho / "steamapps" / "common" / "PalServer",
            caminho / "common" / "PalServer",
        ]

        for candidato in candidatos:
            if (candidato / "PalServer.exe").exists():
                return candidato

        encontrados = list(caminho.rglob("PalServer.exe"))
        if encontrados:
            return encontrados[0].parent

        return caminho

    def validar_raiz_servidor(self, server_path: Path):
        server_path = Path(server_path)

        return {
            "palserver_exe": (server_path / "PalServer.exe").exists(),
            "pasta_pal": (server_path / "Pal").exists(),
            "pasta_engine": (server_path / "Engine").exists(),
            "default_ini": (server_path / "DefaultPalWorldSettings.ini").exists(),
            "saved_config": (server_path / "Pal" / "Saved" / "Config").exists(),
            "ini_windows": (server_path / "Pal" / "Saved" / "Config" / "WindowsServer" / "PalWorldSettings.ini").exists(),
            "ini_linux": (server_path / "Pal" / "Saved" / "Config" / "LinuxServer" / "PalWorldSettings.ini").exists(),
        }

    def preparar_ini_inicial(self, server_path: Path):
        """
        Prepara o PalWorldSettings.ini real usando o DefaultPalWorldSettings.ini
        somente quando o arquivo real não existe ou está vazio.

        O PalForge depois edita apenas:
        Pal/Saved/Config/WindowsServer/PalWorldSettings.ini
        """

        server_path = Path(server_path)

        destino = server_path / "Pal" / "Saved" / "Config" / "WindowsServer" / "PalWorldSettings.ini"
        default_ini = server_path / "DefaultPalWorldSettings.ini"

        if not default_ini.exists():
            return None

        destino.parent.mkdir(parents=True, exist_ok=True)

        precisa_criar = False

        if not destino.exists():
            precisa_criar = True
        else:
            try:
                conteudo_atual = destino.read_text(encoding="utf-8", errors="ignore").strip()
                if not conteudo_atual or "OptionSettings" not in conteudo_atual:
                    precisa_criar = True
            except Exception:
                precisa_criar = True

        if not precisa_criar:
            return destino

        conteudo_default = default_ini.read_text(encoding="utf-8", errors="ignore")

        if "OptionSettings" not in conteudo_default:
            return None

        destino.write_text(conteudo_default, encoding="utf-8")

        return destino

    def encontrar_ini(self, server_path: Path):
        """
        Localiza o PalWorldSettings.ini real.
        Um INI selecionado manualmente tem prioridade, mas só se pertencer
        a este servidor: ao trocar de servidor, o INI anterior é descartado.
        """

        server_path = Path(server_path)

        if getattr(self, "ini_path", None):
            manual = Path(self.ini_path)
            if (
                manual.exists()
                and manual.name == "PalWorldSettings.ini"
                and manual.resolve().is_relative_to(server_path.resolve())
            ):
                return manual

        caminhos = [
            server_path / "Pal" / "Saved" / "Config" / "WindowsServer" / "PalWorldSettings.ini",
            server_path / "Pal" / "Saved" / "Config" / "LinuxServer" / "PalWorldSettings.ini",
        ]

        for caminho in caminhos:
            if caminho.exists():
                try:
                    conteudo = caminho.read_text(encoding="utf-8", errors="ignore")
                    if "OptionSettings" in conteudo:
                        return caminho
                except Exception:
                    pass

        encontrados = [
            caminho
            for caminho in server_path.rglob("PalWorldSettings.ini")
            if caminho.name == "PalWorldSettings.ini"
            and "DefaultPalWorldSettings.ini" not in str(caminho)
        ]

        if encontrados:
            return encontrados[0]

        return None

    def encontrar_pasta_mods(self, server_path: Path):
        server_path = Path(server_path)

        caminhos = [
            server_path / "Pal" / "Content" / "Paks" / "LogicMods",
            server_path / "Pal" / "Content" / "Paks" / "~mods",
            server_path / "Pal" / "Content" / "Paks",
        ]

        for caminho in caminhos:
            if caminho.exists():
                return caminho

        return server_path / "Pal" / "Content" / "Paks" / "LogicMods"

    def listar_mods_local(self):
        if not self.mods_path or not self.mods_path.exists():
            return []

        return sorted(self.mods_path.glob("*.pak"))

    def contar_mods(self):
        return len(self.listar_mods_local())

