import os
import re
import unicodedata

from flask import Flask, render_template, request, jsonify, send_from_directory
from chatbot import RESPOSTA_PADRAO, responder, buscar_versiculo
from ia_gemini import responder_com_ia, gerar_sermao
from modelo_ml import listar_biblioteca, listar_devocionais, resposta_estudo_biblico, registrar_aprendizado, LIVRO_SLUGS, RESPOSTAS_ML
from database import registrar_resposta

app = Flask(__name__)


def _normalizar_texto(texto):
    texto = unicodedata.normalize("NFD", texto.lower())
    return "".join(
        caractere for caractere in texto
        if unicodedata.category(caractere) != "Mn"
    )


def _resposta_livro_biblia(mensagem):
    texto = _normalizar_texto(mensagem)

    if "livros da biblia" in texto or "livros da bíblia" in texto:
        return RESPOSTAS_ML.get("livros_biblia")

    for livro, slug in LIVRO_SLUGS.items():
        livro_normalizado = _normalizar_texto(livro)
        if livro_normalizado in texto or slug in texto:
            return RESPOSTAS_ML.get(slug)

    return None


def _extrair_destaque_versiculo(resposta):
    padrao = re.search(
        r"(?:Versículo do dia:|Versículo para começar:)?\s*"
        r"\*\*(?P<referencia>.+?\s+\d+:\d+(?:-\d+)?)\*\*"
        r"\s*[—-]\s*(?P<texto>.+)",
        resposta,
        re.DOTALL,
    )
    if not padrao:
        return None

    return {
        "referencia": padrao.group("referencia").strip(),
        "texto": padrao.group("texto").strip(),
    }


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/health")
def health():
    return jsonify({"status": "ok"})


@app.route("/service-worker.js")
def service_worker():
    return send_from_directory(app.static_folder, "service-worker.js", mimetype="application/javascript")


@app.route("/livro/365-dias-com-deus.pdf")
def livro_365_dias_com_deus():
    return send_from_directory(
        app.static_folder,
        "365-dias-com-deus.pdf",
        mimetype="application/pdf",
        as_attachment=False,
    )


@app.route("/devocionais")
def devocionais():
    return jsonify({"devocionais": listar_biblioteca()})


@app.route("/sermao", methods=["POST"])
def sermao():
    dados = request.get_json(silent=True)
    tema = (dados or {}).get("tema", "fé").strip() if isinstance(dados, dict) else "fé"
    if not tema:
        tema = "fé"
    return jsonify({"sermao": gerar_sermao(tema)})


@app.route("/chat", methods=["POST"])
def chat():
    dados = request.get_json(silent=True)
    mensagem = dados.get("mensagem", "").strip() if isinstance(dados, dict) else ""
    if not mensagem:
        return jsonify({"erro": "Digite uma pergunta para continuar."}), 400

    # Tentar responder primeiro no servidor com os livros da Bíblia
    resposta_livro = _resposta_livro_biblia(mensagem)
    estudo_apocalipse = resposta_estudo_biblico(mensagem)

    # Consultar a Bíblia completa antes de usar IA ou serviços externos
    resultado_versiculo = buscar_versiculo(mensagem)

    if resultado_versiculo:
        resposta = resultado_versiculo
    else:
        resposta_ia = responder_com_ia(mensagem)
        resposta_local = responder(mensagem)

        if estudo_apocalipse:
            resposta = estudo_apocalipse
        elif resposta_livro:
            resposta = resposta_livro
        elif resposta_ia:
            resposta = resposta_ia
        elif resposta_local != RESPOSTA_PADRAO:
            resposta = resposta_local
        else:
            resposta = resposta_local

    registrar_resposta(mensagem, resposta, categoria="biblia", fonte="chatbot")
    return jsonify({
        "resposta": resposta,
        "destaque": _extrair_destaque_versiculo(resposta),
    })


@app.route("/feedback", methods=["POST"])
def feedback():
    dados = request.get_json(silent=True)
    pergunta = dados.get("pergunta", "").strip().lower() if isinstance(dados, dict) else ""
    if not pergunta:
        return jsonify({"ok": False}), 400

    aprendeu = registrar_aprendizado(pergunta)
    return jsonify({"ok": aprendeu})

if __name__ == "__main__":
    porta = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=porta, debug=False)