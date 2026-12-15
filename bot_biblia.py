import re

from database import (
    buscar_capitulo_local,
    buscar_intervalo_local,
    buscar_palavra_local,
    buscar_versiculo_local,
)


def responder_mensagem(mensagem):
    mensagem = mensagem.strip()
    if mensagem.lower().startswith("buscar:"):
        termo = mensagem.split(":", 1)[1].strip()
        if not termo:
            return "Digite uma palavra após 'buscar:'. Ex: buscar: fé"
        resultados = buscar_palavra_local(termo)
        if not resultados:
            return f"Nenhum versículo encontrado com '{termo}'."
        return "\n".join(
            f"**{livro} {capitulo}:{versiculo}** — {texto}"
            for livro, capitulo, versiculo, texto in resultados
        )

    intervalo = re.match(
        r"^(.+?)\s+(\d+):(\d+)\s*-\s*(\d+)$",
        mensagem,
        re.IGNORECASE,
    )
    if intervalo:
        livro, capitulo, inicio, fim = intervalo.groups()
        resultados = buscar_intervalo_local(
            livro,
            int(capitulo),
            int(inicio),
            int(fim),
        )
        if not resultados:
            return "Versículos não encontrados. Verifique o livro, capítulo e versículo."
        return "\n".join(
            f"**{livro.title()} {int(capitulo)}:{versiculo}** — {texto}"
            for versiculo, texto in resultados
        )

    versiculo = re.match(
        r"^(.+?)\s+(\d+):(\d+)$",
        mensagem,
        re.IGNORECASE,
    )
    if versiculo:
        livro, capitulo, numero = versiculo.groups()
        texto = buscar_versiculo_local(livro, int(capitulo), int(numero))
        if not texto:
            return "Versículo não encontrado. Verifique o livro, capítulo e versículo."
        return f"**{livro.title()} {int(capitulo)}:{int(numero)}** — {texto}"

    capitulo = re.match(r"^(.+?)\s+(\d+)$", mensagem, re.IGNORECASE)
    if capitulo:
        livro, numero = capitulo.groups()
        resultados = buscar_capitulo_local(livro, int(numero))
        if not resultados:
            return "Capítulo não encontrado. Verifique o nome do livro e o número do capítulo."
        return "\n".join(
            f"**{versiculo}.** {texto}"
            for versiculo, texto in resultados
        )

    return (
        "Envie uma referência como:\n"
        "- `João 3:16`\n"
        "- `João 3:16-18`\n"
        "- `Salmos 23`\n"
        "- `buscar: esperança`"
    )
