"""
=============================================
PalForge
Palworld Server Manager

Arquivo: rcon_manager.py
Versão: 1.2.0 base
Autor: Bleidex Games & OpenAI
=============================================
"""

class RconManager:
    def __init__(self, host="127.0.0.1", port=25575, password=""):
        self.host = host
        self.port = int(port)
        self.password = password
        self.connected = False

    def testar_configuracao(self):
        if not self.password:
            return False, "Senha RCON/Admin não configurada."

        if not self.port:
            return False, "Porta RCON inválida."

        return True, "Configuração RCON parece válida."

    def conectar(self):
        ok, msg = self.testar_configuracao()
        self.connected = ok
        return ok, msg

    def desconectar(self):
        self.connected = False
        return True

    def enviar_comando(self, comando):
        if not self.connected:
            return False, "RCON não conectado."

        return False, "Envio real de comandos entra na próxima etapa."

    def salvar_mundo(self):
        return self.enviar_comando("save")

    def broadcast(self, mensagem):
        return self.enviar_comando(f"broadcast {mensagem}")

    def shutdown(self, segundos=60):
        return self.enviar_comando(f"shutdown {segundos}")

    def listar_jogadores(self):
        return self.enviar_comando("showplayers")
