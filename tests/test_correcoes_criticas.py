"""Rodar na raiz do projeto: python -m unittest discover -s tests"""

import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.parser_ini import PalworldConfigParser
from core.paths import migrar_dados_antigos
from core.steamcmd_manager import desinstalar_servidor
from ui.ui_main import PalworldServerManager


class Base(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.raiz = Path(temp.name)

    def criar(self, caminho, texto="x"):
        arquivo = self.raiz / caminho
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(texto, encoding="utf-8")
        return arquivo


class Desinstalar(Base):
    def criar_servidor(self):
        self.criar("srv/PalServer.exe")
        self.criar("srv/Engine/a.dll")
        self.criar("srv/Pal/Content/Paks/Pal.pak")
        self.criar("srv/steamapps/appmanifest_2394010.acf")
        self.outro_jogo = self.criar("srv/steamapps/common/Outro/jogo.exe")
        self.pessoal = self.criar("srv/fotos.txt")
        self.save = self.criar("srv/Pal/Saved/SaveGames/Level.sav", "mundo")
        return self.raiz / "srv"

    def test_recusa_pasta_que_nao_e_servidor(self):
        foto = self.criar("Documentos/foto.txt")
        with self.assertRaises(ValueError):
            desinstalar_servidor(foto.parent)
        self.assertTrue(foto.exists())

    def test_remove_servidor_e_mantem_o_resto(self):
        srv = self.criar_servidor()
        desinstalar_servidor(srv)
        for nome in ("PalServer.exe", "Engine", "Pal/Content", "steamapps/appmanifest_2394010.acf"):
            self.assertFalse((srv / nome).exists(), nome)
        self.assertEqual(self.save.read_text(), "mundo")
        self.assertTrue(self.pessoal.exists())
        self.assertTrue(self.outro_jogo.exists())

    @unittest.skipUnless(sys.platform == "win32", "bloqueio de arquivo do Windows")
    def test_falha_no_meio_preserva_save_e_permite_repetir(self):
        srv = self.criar_servidor()
        with open(srv / "Engine/a.dll"):
            for _ in range(2):
                with self.assertRaises(PermissionError):
                    desinstalar_servidor(srv)
                self.assertEqual(self.save.read_text(), "mundo")
        desinstalar_servidor(srv)
        self.assertEqual(self.save.read_text(), "mundo")
        self.assertFalse((srv / "PalServer.exe").exists())


class TrocarServidor(Base):
    INI = "Pal/Saved/Config/WindowsServer/PalWorldSettings.ini"

    def encontrar(self, atual, servidor):
        return PalworldServerManager.encontrar_ini(SimpleNamespace(ini_path=atual), self.raiz / servidor)

    def test_usa_ini_do_novo_servidor(self):
        a = self.criar(f"A/{self.INI}", "OptionSettings=(X=1)")
        b = self.criar(f"B/{self.INI}", "OptionSettings=(X=1)")
        self.assertEqual(self.encontrar(a, "B"), b)

    def test_nao_herda_ini_quando_novo_servidor_nao_tem(self):
        a = self.criar(f"A/{self.INI}", "OptionSettings=(X=1)")
        (self.raiz / "B").mkdir()
        self.assertIsNone(self.encontrar(a, "B"))

    def test_mantem_ini_manual_do_mesmo_servidor(self):
        self.criar(f"A/{self.INI}", "OptionSettings=(X=1)")
        manual = self.criar("A/outro/PalWorldSettings.ini", "OptionSettings=(X=1)")
        self.assertEqual(self.encontrar(manual, "A"), manual)


class SalvarIni(Base):
    def setUp(self):
        super().setUp()
        self.ini = self.criar("p.ini", 'OptionSettings=(ServerName="a",ExpRate=1.0,Plat=(Steam,Xbox))')
        self.parser = PalworldConfigParser()
        self.parser.load(self.ini)

    def test_recusa_texto_que_corrompe(self):
        for texto in ('Bar 15" top', '"a"', "a\nb", "a\\"):
            with self.subTest(texto), self.assertRaises(ValueError):
                self.parser.set_text("ServerName", texto)

    def test_valor_invalido_nao_altera_arquivo(self):
        antes = self.ini.read_text()
        self.parser.set("ExpRate", "1,PublicPort=5")
        with self.assertRaises(ValueError):
            self.parser.save(self.ini)
        self.assertEqual(self.ini.read_text(), antes)

    def test_salva_e_rele(self):
        self.parser.set_text("ServerName", "Olá, (mundo) d'água")
        self.parser.save(self.ini)
        novo = PalworldConfigParser()
        novo.load(self.ini)
        self.assertEqual(novo.config, self.parser.config)
        self.assertEqual(list(self.raiz.iterdir()), [self.ini])


class Migracao(Base):
    def test_copia_sem_sobrescrever(self):
        self.criar("velho/data/app_settings.json", "velho")
        self.criar("velho/backups/b.ini", "backup")
        atual = self.criar("novo/data/app_settings.json", "novo")
        migrar_dados_antigos(self.raiz / "velho", self.raiz / "novo")
        self.assertEqual(atual.read_text(), "novo")
        self.assertEqual((self.raiz / "novo/backups/b.ini").read_text(), "backup")


if __name__ == "__main__":
    unittest.main()
