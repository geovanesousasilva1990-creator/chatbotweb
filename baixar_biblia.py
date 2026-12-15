import json
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen


FONTE_XML = (
    "https://raw.githubusercontent.com/seven1m/open-bibles/master/"
    "por-arc1911.usfx.xml"
)
SAIDA_JSON = Path("biblia.json")
TOTAL_ESPERADO = 31104
TOTAL_LIVROS_ESPERADO = 66

NOMES_LIVROS = {
    "GEN": "Gênesis",
    "EXO": "Êxodo",
    "LEV": "Levítico",
    "NUM": "Números",
    "DEU": "Deuteronômio",
    "JOS": "Josué",
    "JDG": "Juízes",
    "RUT": "Rute",
    "1SA": "1 Samuel",
    "2SA": "2 Samuel",
    "1KI": "1 Reis",
    "2KI": "2 Reis",
    "1CH": "1 Crônicas",
    "2CH": "2 Crônicas",
    "EZR": "Esdras",
    "NEH": "Neemias",
    "EST": "Ester",
    "JOB": "Jó",
    "PSA": "Salmos",
    "PRO": "Provérbios",
    "ECC": "Eclesiastes",
    "SNG": "Cânticos",
    "ISA": "Isaías",
    "JER": "Jeremias",
    "LAM": "Lamentações",
    "EZK": "Ezequiel",
    "DAN": "Daniel",
    "HOS": "Oséias",
    "JOL": "Joel",
    "AMO": "Amós",
    "OBA": "Obadias",
    "JON": "Jonas",
    "MIC": "Miquéias",
    "NAM": "Naum",
    "HAB": "Habacuque",
    "ZEP": "Sofonias",
    "HAG": "Ageu",
    "ZEC": "Zacarias",
    "MAL": "Malaquias",
    "MAT": "Mateus",
    "MRK": "Marcos",
    "LUK": "Lucas",
    "JHN": "João",
    "ACT": "Atos",
    "ROM": "Romanos",
    "1CO": "1 Coríntios",
    "2CO": "2 Coríntios",
    "GAL": "Gálatas",
    "EPH": "Efésios",
    "PHP": "Filipenses",
    "COL": "Colossenses",
    "1TH": "1 Tessalonicenses",
    "2TH": "2 Tessalonicenses",
    "1TI": "1 Timóteo",
    "2TI": "2 Timóteo",
    "TIT": "Tito",
    "PHM": "Filemom",
    "HEB": "Hebreus",
    "JAS": "Tiago",
    "1PE": "1 Pedro",
    "2PE": "2 Pedro",
    "1JN": "1 João",
    "2JN": "2 João",
    "3JN": "3 João",
    "JUD": "Judas",
    "REV": "Apocalipse",
}


def _baixar_xml(url, tentativas=4):
    for tentativa in range(1, tentativas + 1):
        try:
            with urlopen(url, timeout=60) as resposta:
                return resposta.read()
        except (HTTPError, URLError, TimeoutError):
            if tentativa == tentativas:
                raise
            time.sleep(tentativa * 2)
    raise RuntimeError(f"Não foi possível baixar {url}.")


def _texto_versiculo(paragrafo, marcador):
    partes = [marcador.tail or ""]
    marcador_index = list(paragrafo).index(marcador)
    for elemento in list(paragrafo)[marcador_index + 1 :]:
        if elemento.tag != "f":
            partes.append(elemento.text or "")
            partes.append(elemento.tail or "")
        else:
            partes.append(elemento.tail or "")
    if paragrafo.text:
        partes.insert(0, paragrafo.text)
    return " ".join("".join(partes).split())


def baixar_biblia(saida=SAIDA_JSON):
    saida = Path(saida)
    raiz = ET.fromstring(_baixar_xml(FONTE_XML))
    estrutura = {}
    total_versiculos = 0

    for livro in raiz.findall("book"):
        livro_id = livro.attrib["id"]
        nome_livro = NOMES_LIVROS.get(livro_id)
        if not nome_livro:
            raise RuntimeError(f"Livro desconhecido: {livro_id}.")

        capitulo_atual = None
        for elemento in livro:
            if elemento.tag == "c":
                capitulo_atual = elemento.attrib["id"]
                estrutura.setdefault(nome_livro, {}).setdefault(
                    capitulo_atual, {}
                )
                continue

            if elemento.tag != "p" or capitulo_atual is None:
                continue

            marcador = elemento.find("v")
            if marcador is None:
                continue
            versiculo = marcador.attrib["id"]
            texto = _texto_versiculo(elemento, marcador)
            if not texto:
                raise RuntimeError(
                    f"Versículo vazio em {nome_livro} "
                    f"{capitulo_atual}:{versiculo}."
                )
            estrutura[nome_livro][capitulo_atual][versiculo] = texto
            total_versiculos += 1

    if len(estrutura) != TOTAL_LIVROS_ESPERADO:
        raise RuntimeError(
            f"Foram encontrados {len(estrutura)} livros, "
            f"esperado {TOTAL_LIVROS_ESPERADO}."
        )
    if total_versiculos != TOTAL_ESPERADO:
        raise RuntimeError(
            f"Foram encontrados {total_versiculos} versículos, "
            f"esperado {TOTAL_ESPERADO}."
        )

    with saida.open("w", encoding="utf-8") as arquivo:
        json.dump(estrutura, arquivo, ensure_ascii=False, indent=2)

    print(
        f"Baixados {total_versiculos} versículos de {len(estrutura)} livros "
        f"para {saida}."
    )
    return total_versiculos


if __name__ == "__main__":
    baixar_biblia()
