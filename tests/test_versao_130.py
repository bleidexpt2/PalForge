import json
import os
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import auto_backup, backup_manager, bans, mods_manager, preferences_manager, world_backup
from core.config_schema import CONFIG_SCHEMA
from core.validator import validar_alteracoes


class Pasta(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.raiz = Path(temp.name)

    def trocar(self, alvo, nome, valor):
        patch = mock.patch.object(alvo, nome, valor)
        patch.start()
        self.addCleanup(patch.stop)

    def criar(self, caminho, texto="x"):
        arquivo = self.raiz / caminho
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(texto, encoding="utf-8")
        return arquivo


class Mods(Pasta):
    PAKS = "Pal/Content/Paks"

    def mod(self, nome):
        return next(m for m in mods_manager.listar_mods(self.raiz) if m.nome == nome)

    def test_desativar_sai_de_paks_e_reativar_volta(self):
        pak = self.criar(f"{self.PAKS}/~mods/Pasta/a.pak")
        utoc = self.criar(f"{self.PAKS}/~mods/Pasta/a.utoc")
        mods_manager.alternar_mod(self.raiz, self.mod("a.pak"))
        self.assertFalse(pak.exists() or utoc.exists())
        self.assertEqual(list((self.raiz / self.PAKS).rglob("a.*")), [])
        self.assertFalse(self.mod("a.pak").ativo)
        mods_manager.alternar_mod(self.raiz, self.mod("a.pak"))
        self.assertTrue(pak.exists() and utoc.exists())

    def test_ignora_paks_do_jogo_mas_nao_mods(self):
        for nome in ("Pal-WindowsServer.pak", "pakchunk0-Windows.pak", "pakchunk99-Mod_P.pak", "PalMod.pak"):
            self.criar(f"{self.PAKS}/{nome}")
        self.assertEqual(
            {m.nome for m in mods_manager.listar_mods(self.raiz)}, {"pakchunk99-Mod_P.pak", "PalMod.pak"}
        )

    def test_falha_devolve_arquivos(self):
        pak = self.criar(f"{self.PAKS}/LogicMods/a.pak")
        self.criar(f"{self.PAKS}/LogicMods/a.ucas")
        original = mods_manager.shutil.move

        def mover(origem, destino):
            if str(origem).endswith(".ucas"):
                raise PermissionError
            return original(origem, destino)

        with mock.patch.object(mods_manager.shutil, "move", mover), self.assertRaises(PermissionError):
            mods_manager.alternar_mod(self.raiz, self.mod("a.pak"))
        self.assertTrue(pak.exists())

    def test_migra_desativados_antigos(self):
        self.criar(f"{self.PAKS}/LogicMods/ativo.pak")
        self.criar(f"{self.PAKS}/DisabledMods/velho.pak")
        self.assertEqual(mods_manager.migrar_desativados_antigos(self.raiz), 1)
        self.assertFalse((self.raiz / self.PAKS / "DisabledMods").exists())
        self.assertFalse(self.mod("velho.pak").ativo)
        mods_manager.alternar_mod(self.raiz, self.mod("velho.pak"))
        self.assertTrue((self.raiz / self.PAKS / "LogicMods/velho.pak").exists())


class Validacao(unittest.TestCase):
    def test_recusa_invalidos(self):
        for chave, valor in (
            ("ExpRate", "abc"), ("ExpRate", ""), ("ExpRate", "-1"), ("ExpRate", "1,2,3"),
            ("PublicPort", "70000"), ("PublicPort", "82.5"), ("ServerPlayerMaxNum", "0"),
            ("DeathPenalty", "Tudo"), ("ServerName", 'a"b'),
        ):
            with self.subTest(chave=chave, valor=valor):
                self.assertIn(chave, validar_alteracoes({chave: valor}, {})[1])

    def test_normaliza(self):
        valores, erros = validar_alteracoes({"ExpRate": "1,5", "DeathPenalty": "item", "ServerName": "Olá"}, {})
        self.assertEqual((valores, erros), ({"ExpRate": "1.5", "DeathPenalty": "Item", "ServerName": "Olá"}, {}))

    def test_portas_iguais(self):
        self.assertIn("RCONPort", validar_alteracoes({"RCONPort": "8212"}, {"RESTAPIPort": "8212"})[1])

    def test_padroes_do_programa_sao_validos(self):
        campos = {f["key"]: str(f["default"]) for f in CONFIG_SCHEMA if f["type"] != "bool"}
        self.assertEqual(validar_alteracoes(campos, {})[1], {})


class Preferencias(Pasta):
    def test_ignora_antigas_e_invalidas(self):
        arquivo = self.criar("p.json", json.dumps(
            {"theme": "Dark", "backup_limit": 5, "world_backup_hours": 0, "world_backup_limit": True}))
        self.trocar(preferences_manager, "PREFERENCES_FILE", arquivo)
        dados = preferences_manager.carregar_preferencias()
        self.assertEqual(set(dados), set(preferences_manager.DEFAULT_PREFERENCES))
        self.assertEqual((dados["backup_limit"], dados["world_backup_hours"], dados["world_backup_limit"]), (5, 2, 12))

    def test_limite_apaga_os_backups_mais_antigos(self):
        self.trocar(backup_manager, "BACKUP_DIR", self.raiz / "bk")
        self.trocar(backup_manager, "carregar_preferencias", lambda: {"backup_limit": 2})
        for dia in ("01", "02", "03"):
            self.criar(f"bk/PalWorldSettings_backup_2020-01-{dia}_00-00-00.ini")
        novo = backup_manager.criar_backup_ini(self.criar("a.ini"))
        self.assertEqual([p.name for p in backup_manager.listar_backups()],
                         [novo.name, "PalWorldSettings_backup_2020-01-03_00-00-00.ini"])


class BackupAutomatico(Pasta):
    def setUp(self):
        super().setUp()
        self.trocar(world_backup, "WORLD_BACKUP_DIR", self.raiz / "bk")
        self.ligado = True
        self.trocar(auto_backup, "processo_rodando", lambda: self.ligado)
        self.a, self.b = self.raiz / "a/PalServer", self.raiz / "b/PalServer"
        for nome in "ab":
            self.criar(f"{nome}/PalServer/Pal/Saved/SaveGames/0/X/Level.sav")

    def test_quando_fazer(self):
        self.assertTrue(auto_backup.backup_devido(self.a, 2))
        arquivo = auto_backup.fazer_backup(self.a, None, 5)
        self.assertFalse(auto_backup.backup_devido(self.a, 2))
        velho = time.time() - 2 * 3600 - 5
        os.utime(arquivo, (velho, velho))
        self.assertTrue(auto_backup.backup_devido(self.a, 2))
        self.ligado = False
        self.assertFalse(auto_backup.backup_devido(self.a, 2))

    def test_limite_so_apaga_automaticos_do_mesmo_servidor(self):
        manual = world_backup.criar_backup_mundo(self.a)
        outro = auto_backup.fazer_backup(self.b, None, 2)
        for i in range(4):
            arquivo = auto_backup.fazer_backup(self.a, None, 2)
            os.utime(arquivo, (time.time() + i, time.time() + i))
        self.assertTrue(manual.exists() and outro.exists() and arquivo.exists())
        self.assertEqual(len(world_backup.listar_automaticos(self.a)), 2)


class Banidos(Pasta):
    def test_por_servidor(self):
        self.trocar(bans, "ARQUIVO", self.raiz / "d/b.json")
        bans.registrar_ban("C:/A", "steam_1", "Zé")
        self.assertEqual(bans.listar_banidos("C:/A"), {"steam_1": "Zé"})
        self.assertEqual(bans.listar_banidos("C:/B"), {})
        bans.remover_ban("C:/A", "steam_1")
        self.assertEqual(bans.listar_banidos("C:/A"), {})


if __name__ == "__main__":
    unittest.main()
