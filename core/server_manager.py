from pathlib import Path
from datetime import datetime
import shutil
import socket
import subprocess
import os

from core.paths import BACKUP_DIR
from core.parser_ini import PalworldConfigParser
from core.settings_manager import salvar_server_path


IGNORED_PAKS = {
    "Pal-WindowsServer.pak",
    "Pal-Windows.pak",
    "pakchunk0-Windows.pak",
    "pakchunk1-Windows.pak",
    "pakchunk2-Windows.pak",
    "pakchunk0-WindowsServer.pak",
    "pakchunk1-WindowsServer.pak",
    "pakchunk2-WindowsServer.pak",
}


class ServerManager:
    def __init__(self):
        self.server_path = None
        self.ini_path = None
        self.mods_path = None
        self.parser = PalworldConfigParser()
        self.config = {}

    def localizar_servidor(self, caminho):
        self.server_path = Path(caminho)
        self.ini_path = self.encontrar_ini(self.server_path)
        self.mods_path = self.encontrar_pasta_mods(self.server_path)

        if not self.ini_path or not self.ini_path.exists():
            raise FileNotFoundError("Não encontrei o PalWorldSettings.ini nessa pasta.")

        salvar_server_path(self.server_path)
        self.config = self.parser.load(self.ini_path)
        return True

    def carregar_ultimo_servidor(self, caminho):
        if not caminho:
            return False
        caminho = Path(caminho)
        if not caminho.exists():
            return False
        try:
            return self.localizar_servidor(caminho)
        except Exception:
            return False

    def encontrar_ini(self, server_path: Path):
        caminhos = [
            server_path / "Pal" / "Saved" / "Config" / "WindowsServer" / "PalWorldSettings.ini",
            server_path / "Pal" / "Saved" / "Config" / "LinuxServer" / "PalWorldSettings.ini",
        ]
        for caminho in caminhos:
            if caminho.exists():
                return caminho

        encontrados = list(server_path.rglob("PalWorldSettings.ini"))
        return encontrados[0] if encontrados else None

    def encontrar_pasta_mods(self, server_path: Path):
        caminhos = [
            server_path / "Pal" / "Content" / "Paks" / "LogicMods",
            server_path / "Pal" / "Content" / "Paks" / "~mods",
        ]
        for caminho in caminhos:
            if caminho.exists():
                return caminho

        # Pasta padrão para mods. Será criada quando o usuário importar um mod.
        return server_path / "Pal" / "Content" / "Paks" / "LogicMods"

    def listar_mods(self):
        if not self.mods_path or not Path(self.mods_path).exists():
            return []

        mods = []
        for pak in Path(self.mods_path).glob("*.pak"):
            if pak.name not in IGNORED_PAKS:
                mods.append(pak)
        return sorted(mods)

    def contar_mods(self):
        return len(self.listar_mods())

    def contar_backups(self):
        pasta_backup = BACKUP_DIR
        if not pasta_backup.exists():
            return 0
        return len(list(pasta_backup.glob("*.ini")))

    def criar_backup_ini(self):
        if not self.ini_path or not Path(self.ini_path).exists():
            raise FileNotFoundError("Arquivo INI não encontrado para backup.")

        pasta_backup = BACKUP_DIR
        pasta_backup.mkdir(parents=True, exist_ok=True)

        data = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        destino = pasta_backup / f"PalWorldSettings_backup_{data}.ini"

        shutil.copy2(self.ini_path, destino)
        return destino

    def salvar_config(self):
        if not self.ini_path:
            raise FileNotFoundError("Nenhum INI carregado.")

        backup = self.criar_backup_ini()
        self.parser.save(self.ini_path)
        return backup

    def get(self, chave, default=""):
        return self.parser.get(chave, default)

    def set(self, chave, valor):
        self.parser.set(chave, valor)
        self.config = self.parser.config

    def get_server_name(self):
        nome = self.get("ServerName", '"Default Palworld Server"')
        return str(nome).strip('"')

    def get_max_players(self):
        return self.get("ServerPlayerMaxNum", "32")

    def get_public_port(self):
        try:
            return int(float(self.get("PublicPort", "8211")))
        except ValueError:
            return 8211

    def get_ini_path(self):
        return self.ini_path

    def get_server_path(self):
        return self.server_path

    def get_mods_path(self):
        return self.mods_path

    def processo_palserver_rodando(self):
        nomes = [
            "PalServer-Win64-Shipping-Cmd.exe",
            "PalServer-Win64-Shipping.exe",
            "PalServer.exe",
        ]

        if os.name == "nt":
            try:
                resultado = subprocess.run(
                    ["tasklist"],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="ignore",
                    timeout=5,
                )
                saida = resultado.stdout.lower()
                return any(nome.lower() in saida for nome in nomes)
            except Exception:
                return False

        try:
            resultado = subprocess.run(
                ["pgrep", "-f", "PalServer"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            return resultado.returncode == 0
        except Exception:
            return False

    def porta_respondendo(self, host="127.0.0.1", timeout=0.4):
        porta = self.get_public_port()
        try:
            with socket.create_connection((host, porta), timeout=timeout):
                return True
        except Exception:
            return False

    def servidor_online(self):
        # Para servidor local iniciado pela Steam, detectar processo é o método mais confiável.
        if self.processo_palserver_rodando():
            return True
        # Fallback: tenta porta local configurada.
        return self.porta_respondendo()

    def get_dashboard_data(self):
        server_loaded = self.server_path is not None and self.ini_path is not None
        online = self.servidor_online() if server_loaded else False

        return {
            "server_loaded": server_loaded,
            "online": online,
            "server_name": self.get_server_name() if server_loaded else "Não carregado",
            "server_path": str(self.server_path) if self.server_path else "Nenhum servidor selecionado",
            "ini_path": str(self.ini_path) if self.ini_path else "INI não localizado",
            "mods_path": str(self.mods_path) if self.mods_path else "Pasta de mods não localizada",
            "mods_count": self.contar_mods(),
            "backups_count": self.contar_backups(),
            "max_players": self.get_max_players() if server_loaded else "--",
            "public_port": self.get_public_port() if server_loaded else "--",
            "status_text": "Online" if online else ("Offline" if server_loaded else "Aguardando"),
        }
