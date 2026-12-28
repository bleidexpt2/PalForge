import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core import steamcmd_manager


class CodigosDeSaida(unittest.TestCase):
    def instalar(self, codigos):
        with tempfile.TemporaryDirectory() as pasta:
            with mock.patch.object(steamcmd_manager, "executar_steamcmd", side_effect=codigos) as executar:
                try:
                    steamcmd_manager.instalar_ou_atualizar_servidor(pasta)
                finally:
                    self.execucoes = executar.call_count

    def test_repete_quando_o_steamcmd_se_atualiza(self):
        self.instalar([7, 0])
        self.assertEqual(self.execucoes, 2)

    def test_desiste_depois_do_limite(self):
        with self.assertRaises(RuntimeError):
            self.instalar([7, 7, 7])
        self.assertEqual(self.execucoes, 3)

    def test_outro_erro_nao_repete(self):
        with self.assertRaises(RuntimeError):
            self.instalar([8])
        self.assertEqual(self.execucoes, 1)


if __name__ == "__main__":
    unittest.main()
