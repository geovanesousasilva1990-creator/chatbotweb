import json
import tempfile
import unittest
from pathlib import Path

from converter_biblia import converter


class TestConverterBiblia(unittest.TestCase):
    def test_converte_lista_para_estrutura_aninhada(self):
        with tempfile.TemporaryDirectory() as diretorio:
            entrada = Path(diretorio) / "biblia_bruta.json"
            saida = Path(diretorio) / "biblia.json"
            entrada.write_text(
                json.dumps(
                    [
                        {
                            "book": "João",
                            "chapter": 3,
                            "verse": 16,
                            "text": "Porque Deus amou o mundo.",
                        }
                    ],
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

            quantidade = converter(entrada, saida)

            self.assertEqual(quantidade, 1)
            self.assertEqual(
                json.loads(saida.read_text(encoding="utf-8")),
                {"João": {"3": {"16": "Porque Deus amou o mundo."}}},
            )

    def test_rejeita_formato_invalido(self):
        with tempfile.TemporaryDirectory() as diretorio:
            entrada = Path(diretorio) / "biblia_bruta.json"
            entrada.write_text("{}", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "lista"):
                converter(entrada, Path(diretorio) / "biblia.json")


if __name__ == "__main__":
    unittest.main()
