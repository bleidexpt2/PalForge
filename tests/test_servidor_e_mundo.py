import json
import sys
import tempfile
import threading
import unittest
import zipfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import process_manager, server_control, world_backup
from core.parser_ini import PalworldConfigParser
from core.rest_api import PalworldRestApi, RestApiError, api_do_ini


class Pasta(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.raiz = Path(temp.name)


class Mundo(Pasta):
    def setUp(self):
        super().setUp()
        self.srv = self.raiz / "srv"
        self.save = self.srv / "Pal/Saved/SaveGames/0/ABC/Level.sav"
        self.save.parent.mkdir(parents=True)
        self.save.write_text("v1")
        self.ligado = False
        for alvo, valor in (
            (mock.patch.object(world_backup, "WORLD_BACKUP_DIR", self.raiz / "bk"), None),
            (mock.patch.object(process_manager, "processo_rodando", lambda: self.ligado), None),
        ):
            alvo.start()
            self.addCleanup(alvo.stop)

    def sobras(self):
        return [p.name for p in (self.srv / "Pal/Saved").iterdir() if p.name != "SaveGames"]

    def test_backup_e_restauracao(self):
        backup = world_backup.criar_backup_mundo(self.srv)
        self.save.write_text("v2")
        novo = self.save.with_name("Novo.sav")
        novo.write_text("x")
        seguranca = world_backup.restaurar_backup_mundo(backup, self.srv)
        self.assertEqual(self.save.read_text(), "v1")
        self.assertFalse(novo.exists())
        self.assertEqual(self.sobras(), [])
        world_backup.restaurar_backup_mundo(seguranca, self.srv)
        self.assertEqual(self.save.read_text(), "v2")

    def test_recusa_com_servidor_ligado(self):
        backup = world_backup.criar_backup_mundo(self.srv)
        self.ligado = True
        with self.assertRaises(RuntimeError):
            world_backup.restaurar_backup_mundo(backup, self.srv)

    def test_backup_invalido_nao_toca_no_mundo(self):
        danificado = self.raiz / "a.zip"
        danificado.write_text("nada")
        malicioso = self.raiz / "b.zip"
        with zipfile.ZipFile(malicioso, "w") as z:
            z.writestr("SaveGames/../../Level.sav", "x")
        for arquivo in (danificado, malicioso):
            with self.subTest(arquivo.name), self.assertRaises(ValueError):
                world_backup.restaurar_backup_mundo(arquivo, self.srv)
        self.assertEqual(self.save.read_text(), "v1")

    def test_falha_na_troca_devolve_mundo_atual(self):
        backup = world_backup.criar_backup_mundo(self.srv)
        self.save.write_text("v2")
        original = Path.rename

        def rename(origem, destino):
            if "_palforge_novo_" in str(origem):
                raise OSError("falha")
            return original(origem, destino)

        with mock.patch.object(Path, "rename", rename), self.assertRaises(OSError):
            world_backup.restaurar_backup_mundo(backup, self.srv)
        self.assertEqual(self.save.read_text(), "v2")
        self.assertEqual(self.sobras(), [])

    def test_sem_mundo(self):
        self.save.unlink()
        with self.assertRaises(FileNotFoundError):
            world_backup.criar_backup_mundo(self.srv)

    def test_avisa_mundo_de_outro_servidor(self):
        cfg = self.srv / "Pal/Saved/Config/WindowsServer/GameUserSettings.ini"
        cfg.parent.mkdir(parents=True)
        cfg.write_text("[x]\nDedicatedServerName=ABC\n")
        self.assertFalse(world_backup.mundo_ativo_ausente(self.srv))
        cfg.write_text("[x]\nDedicatedServerName=OUTRO\n")
        self.assertTrue(world_backup.mundo_ativo_ausente(self.srv))


class Desligamento(Pasta):
    def setUp(self):
        super().setUp()
        self.chamadas = []
        self.falhar = None
        teste = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def responder(self):
                corpo = self.rfile.read(int(self.headers.get("Content-Length") or 0))
                rota = self.path.rsplit("/", 1)[-1]
                teste.chamadas.append((rota, corpo, self.headers["Authorization"]))
                self.send_response(500 if rota == teste.falhar else 200)
                self.end_headers()
                self.wfile.write(json.dumps({"currentplayernum": 3}).encode() if rota == "metrics" else b"OK")

            do_GET = do_POST = responder

        servidor = HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=servidor.serve_forever, kwargs={"poll_interval": 0.01}, daemon=True).start()
        self.addCleanup(servidor.server_close)
        self.addCleanup(servidor.shutdown)
        self.api = PalworldRestApi("segredo", servidor.server_port)

    def test_salva_antes_e_avisa_jogadores(self):
        with mock.patch.object(server_control, "processo_rodando", return_value=False):
            server_control.parar_com_seguranca(self.api)
        self.assertEqual([c[0] for c in self.chamadas], ["metrics", "save", "shutdown"])
        self.assertEqual(json.loads(self.chamadas[2][1])["waittime"], 30)
        self.assertEqual(self.chamadas[0][2], "Basic YWRtaW46c2VncmVkbw==")

    def test_nao_desliga_se_salvar_falhar(self):
        self.falhar = "save"
        with self.assertRaises(RestApiError):
            server_control.parar_com_seguranca(self.api)
        self.assertNotIn("shutdown", [c[0] for c in self.chamadas])

    def test_ativar_no_ini(self):
        ini = self.raiz / "p.ini"
        ini.write_text('OptionSettings=(ServerName="a",AdminPassword="",RESTAPIEnabled=False,RESTAPIPort=8212)')
        self.assertIsNone(api_do_ini(ini))
        with mock.patch.object(server_control, "criar_backup_ini") as backup:
            self.assertTrue(server_control.ativar_desligamento_seguro(ini))
            self.assertFalse(server_control.ativar_desligamento_seguro(ini))
        self.assertEqual(backup.call_count, 2)
        self.assertIsNotNone(api_do_ini(ini))
        parser = PalworldConfigParser()
        self.assertEqual(parser.load(ini)["ServerName"], '"a"')


@unittest.skipUnless(sys.platform == "win32", "tasklist")
class SemPsutil(unittest.TestCase):
    def test_detecta_processo_pelo_tasklist(self):
        with mock.patch.object(process_manager, "_get_psutil", return_value=None):
            with mock.patch.object(process_manager, "SERVER_PROCESS_NAMES", [Path(sys.executable).name]):
                self.assertTrue(process_manager.processo_rodando())
                self.assertNotEqual(process_manager.obter_status_processo()["ram"], "--")
            with mock.patch.object(process_manager, "SERVER_PROCESS_NAMES", ["nao-existe.exe"]):
                self.assertFalse(process_manager.processo_rodando())


if __name__ == "__main__":
    unittest.main()
