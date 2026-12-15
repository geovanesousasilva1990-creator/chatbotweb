import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from baixar_biblia import baixar_biblia


class TestBaixarBiblia(unittest.TestCase):
    def test_baixa_e_monta_json(self):
        xml = """<?xml version="1.0" encoding="utf-8"?>
        <usfx>
          <book id="JHN">
            <c id="3" />
            <p><v id="16" />Porque Deus <it>amou</it> o mundo.<f><ft>nota</ft></f><ve /></p>
          </book>
        </usfx>
        """
        with tempfile.TemporaryDirectory() as diretorio:
            saida = Path(diretorio) / "biblia.json"
            with (
                patch("baixar_biblia._baixar_xml", return_value=xml.encode()),
                patch("baixar_biblia.NOMES_LIVROS", {"JHN": "João"}),
                patch("baixar_biblia.TOTAL_ESPERADO", 1),
                patch("baixar_biblia.TOTAL_LIVROS_ESPERADO", 1),
            ):
                quantidade = baixar_biblia(saida)

            self.assertEqual(quantidade, 1)
            self.assertEqual(
                json.loads(saida.read_text(encoding="utf-8")),
                {"João": {"3": {"16": "Porque Deus amou o mundo."}}},
            )


if __name__ == "__main__":
    unittest.main()
