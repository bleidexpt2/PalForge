"""
PalForge - cliente da REST API oficial do servidor Palworld.
"""

import base64
import json
import urllib.error
import urllib.request

from core.parser_ini import PalworldConfigParser


class RestApiError(Exception):
    pass


class PalworldRestApi:
    def __init__(self, senha, porta=8212, host="127.0.0.1", timeout=5):
        self.base = f"http://{host}:{int(porta)}/v1/api"
        self.timeout = timeout
        credencial = base64.b64encode(f"admin:{senha}".encode("utf-8")).decode("ascii")
        self.headers = {
            "Authorization": f"Basic {credencial}",
            "Accept": "application/json",
            "Content-Type": "application/json",
        }
        # O servidor é local: um proxy configurado no Windows não deve interferir.
        self._abrir = urllib.request.build_opener(urllib.request.ProxyHandler({})).open

    def _chamar(self, metodo, rota, dados=None, timeout=None):
        corpo = None

        if metodo == "POST":
            corpo = json.dumps(dados).encode("utf-8") if dados is not None else b""

        pedido = urllib.request.Request(
            f"{self.base}/{rota}", data=corpo, headers=self.headers, method=metodo
        )

        try:
            with self._abrir(pedido, timeout=timeout or self.timeout) as resposta:
                conteudo = resposta.read().decode("utf-8", errors="replace")
        except urllib.error.HTTPError as erro:
            if erro.code == 401:
                raise RestApiError("Senha de administrador recusada pelo servidor.") from erro
            raise RestApiError(f"A REST API respondeu com erro {erro.code}.") from erro
        except OSError as erro:
            raise RestApiError(
                "A REST API não respondeu. Se ela foi ativada agora, "
                "reinicie o servidor para valer."
            ) from erro

        try:
            return json.loads(conteudo)
        except ValueError:
            return conteudo

    def metricas(self, timeout=None):
        dados = self._chamar("GET", "metrics", timeout=timeout)
        return dados if isinstance(dados, dict) else {}

    def jogadores(self):
        dados = self._chamar("GET", "players")
        lista = dados.get("players") if isinstance(dados, dict) else None
        return [item for item in lista or [] if isinstance(item, dict)]

    def anunciar(self, mensagem):
        self._chamar("POST", "announce", {"message": mensagem})

    def expulsar(self, userid, mensagem):
        self._chamar("POST", "kick", {"userid": userid, "message": mensagem})

    def banir(self, userid, mensagem):
        self._chamar("POST", "ban", {"userid": userid, "message": mensagem})

    def desbanir(self, userid):
        self._chamar("POST", "unban", {"userid": userid})

    def salvar_mundo(self):
        self._chamar("POST", "save", timeout=60)

    def desligar(self, segundos, mensagem):
        self._chamar("POST", "shutdown", {"waittime": int(segundos), "message": mensagem})


def api_do_ini(ini_path):
    """
    Cria o cliente com os dados do PalWorldSettings.ini.
    Retorna None quando a REST API está desativada ou sem senha de admin.
    """

    if not ini_path:
        return None

    parser = PalworldConfigParser()

    try:
        parser.load(ini_path)
        porta = int(parser.get("RESTAPIPort", "8212"))
    except (OSError, ValueError):
        return None

    senha = str(parser.get("AdminPassword", "")).strip('"')

    if parser.get("RESTAPIEnabled", "False").lower() != "true" or not senha:
        return None

    return PalworldRestApi(senha, porta)
