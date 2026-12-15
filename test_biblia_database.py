import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import database
from bot_biblia import responder_mensagem


class TestBibliaDatabase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "biblia.db"
        self.json_path = Path(self.temp_dir.name) / "biblia.json"
        self.json_path.write_text(
            json.dumps(
                {
                    "João": {
                        "3": {
                            "16": "Porque Deus amou o mundo.",
                            "17": "Porque Deus enviou o Filho.",
                            "18": "Quem nele crê não é condenado.",
                        }
                    },
                    "Salmos": {
                        "23": {
                            "1": "O Senhor é o meu pastor.",
                            "2": "Ele me faz repousar.",
                        }
                    },
                },
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        self.patch_db = patch.object(database, "SQLITE_DB_PATH", self.db_path)
        self.patch_db.start()

    def tearDown(self):
        self.patch_db.stop()
        self.temp_dir.cleanup()

    def test_importa_e_consulta_versiculo(self):
        self.assertEqual(database.importar_biblia(self.json_path), 5)
        self.assertEqual(
            database.buscar_versiculo_local("joão", 3, 16),
            "Porque Deus amou o mundo.",
        )

    def test_responde_intervalo_capitulo_e_busca(self):
        database.importar_biblia(self.json_path)

        intervalo = responder_mensagem("João 3:16-18")
        self.assertIn("João 3:16", intervalo)
        self.assertIn("João 3:18", intervalo)

        capitulo = responder_mensagem("Salmos 23")
        self.assertIn("**1.** O Senhor é o meu pastor.", capitulo)
        self.assertIn("**2.** Ele me faz repousar.", capitulo)

        busca = responder_mensagem("buscar: pastor")
        self.assertIn("Salmos 23:1", busca)

    def test_rejeita_json_com_formato_invalido(self):
        self.json_path.write_text("[]", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "objeto"):
            database.importar_biblia(self.json_path)

    def test_sugere_livro_e_lista_os_livros(self):
        database.importar_biblia(self.json_path)

        resposta_livros = responder_mensagem("liste todos os livros da Bíblia")
        self.assertIn("2 livros", resposta_livros)
        self.assertIn("João", resposta_livros)
        self.assertIn("Salmos", resposta_livros)

        resposta_sugestao = responder_mensagem("sugira um livro")
        self.assertIn("Livro sugerido:", resposta_sugestao)
        self.assertIn("Versículo para começar:", resposta_sugestao)

        resposta_dia = responder_mensagem("versículo do dia")
        self.assertIn("Versículo do dia:", resposta_dia)


if __name__ == "__main__":
    unittest.main()
