import re
import unicodedata

from database import (
    buscar_capitulo_local,
    buscar_intervalo_local,
    buscar_palavra_local,
    buscar_versiculo_aleatorio_local,
    buscar_versiculo_local,
    listar_livros_local,
)


def _normalizar_texto(texto):
    texto_normalizado = unicodedata.normalize("NFD", texto.lower())
    return "".join(
        caractere
        for caractere in texto_normalizado
        if unicodedata.category(caractere) != "Mn"
    )


def responder_mensagem(mensagem):
    mensagem = mensagem.strip()
    mensagem_normalizada = _normalizar_texto(mensagem)

    solicita_lista_livros = (
        ("lista" in mensagem_normalizada or "liste" in mensagem_normalizada or "listar" in mensagem_normalizada)
        and "livros" in mensagem_normalizada
        and "biblia" in mensagem_normalizada
    )
    pergunta_sobre_livros = (
        "quais" in mensagem_normalizada
        and "livros" in mensagem_normalizada
        and "biblia" in mensagem_normalizada
    )
    if solicita_lista_livros or pergunta_sobre_livros:
        livros = listar_livros_local()
        if not livros:
            return "A Bíblia completa ainda não está disponível."
        return (
            f"Os {len(livros)} livros da Bíblia são:\n"
            + "\n".join(f"- {livro}" for livro in livros)
        )

    if (
        "sugira" in mensagem_normalizada
        or "recomende" in mensagem_normalizada
        or "versiculo do dia" in mensagem_normalizada
        or "versículo do dia" in mensagem_normalizada
    ):
        resultado = buscar_versiculo_aleatorio_local()
        if not resultado:
            return "A Bíblia completa ainda não está disponível."
        livro, capitulo, versiculo, texto = resultado
        if "livro" in mensagem_normalizada:
            return (
                f"Livro sugerido: **{livro}**.\n"
                f"Versículo para começar: **{livro} {capitulo}:{versiculo}** — {texto}"
            )
        return f"Versículo do dia: **{livro} {capitulo}:{versiculo}** — {texto}"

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
