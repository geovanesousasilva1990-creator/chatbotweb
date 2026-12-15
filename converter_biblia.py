import json
from pathlib import Path


ENTRADA_JSON = Path("biblia_bruta.json")
SAIDA_JSON = Path("biblia.json")


def converter(entrada=ENTRADA_JSON, saida=SAIDA_JSON):
    entrada = Path(entrada)
    saida = Path(saida)

    with entrada.open("r", encoding="utf-8") as arquivo:
        itens = json.load(arquivo)

    if not isinstance(itens, list):
        raise ValueError("O arquivo bruto deve conter uma lista de versículos.")

    estrutura = {}
    for indice, item in enumerate(itens, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"O item {indice} deve ser um objeto.")

        campos = ("book", "chapter", "verse", "text")
        ausentes = [campo for campo in campos if campo not in item]
        if ausentes:
            raise ValueError(
                f"O item {indice} não possui os campos obrigatórios: "
                f"{', '.join(ausentes)}."
            )

        livro = str(item["book"]).strip()
        capitulo = str(item["chapter"]).strip()
        versiculo = str(item["verse"]).strip()
        texto = str(item["text"]).strip()

        if not livro or not capitulo or not versiculo or not texto:
            raise ValueError(f"O item {indice} possui campos vazios.")

        int(capitulo)
        int(versiculo)
        estrutura.setdefault(livro, {}).setdefault(capitulo, {})[versiculo] = texto

    with saida.open("w", encoding="utf-8") as arquivo:
        json.dump(estrutura, arquivo, ensure_ascii=False, indent=2)

    print(f"Arquivo {saida} gerado com sucesso.")
    return len(itens)


if __name__ == "__main__":
    converter()
