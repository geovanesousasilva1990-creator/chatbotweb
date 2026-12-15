import unittest

from modelo_ml import responder_com_aprendizado


class TestBibliasBooks(unittest.TestCase):
    def test_reconhece_pergunta_sobre_livros(self):
        resposta = responder_com_aprendizado("quais são os livros da Bíblia")
        self.assertIsNotNone(resposta)

    def test_reconhece_livro_da_biblia(self):
        resposta = responder_com_aprendizado("gênesis")
        self.assertIsNotNone(resposta)

    def test_reconhece_hino_da_harpa_crista(self):
        from chatbot import responder

        resposta = responder("quero um hino da harpa crista")
        self.assertIn("Harpa Cristã", resposta)
        self.assertIn("Maranata", resposta)

    def test_livro_da_biblia_informa_capitulos_e_versiculos(self):
        from chatbot import responder

        resposta = responder("quantos capitulos e versiculos tem genesis")
        self.assertIn("Gênesis", resposta)
        self.assertIn("50", resposta)
        self.assertIn("1533", resposta)

    def test_livro_da_biblia_tem_versiculo_completo(self):
        from modelo_ml import listar_biblioteca

        biblioteca = listar_biblioteca()
        gensis = next(item for item in biblioteca if item["titulo"] == "Gênesis")
        self.assertIn("No princípio criou Deus os céus e a terra", gensis["leitura"])
        self.assertIn("Gênesis 1:1", gensis["leitura"])

    def test_responde_diretamente_o_primeiro_livro_da_biblia(self):
        from chatbot import responder

        resposta = responder("qual foi o primeiro livro da Bíblia")
        self.assertIn("Gênesis", resposta)

    def test_reconhece_discipulos_sem_confundir_com_moises(self):
        from chatbot import responder

        resposta = responder("fale sobre os discípulos")
        self.assertIn("doze apóstolos", resposta)
        self.assertNotIn("Moisés", resposta)

    def test_oferece_leitura_original_de_um_devocional(self):
        from chatbot import responder

        resposta = responder("quero ler O Salvador Chegou")
        self.assertIn("Leia: Lucas 2:10-11", resposta)
        self.assertIn("Pratique:", resposta)

    def test_biblioteca_retorna_todos_os_devocionais(self):
        from app import app

        resposta = app.test_client().get("/devocionais")
        self.assertEqual(resposta.status_code, 200)
        self.assertGreaterEqual(len(resposta.json["devocionais"]), 19)
        self.assertTrue(any(item["categoria"] == "Bíblia Completa" for item in resposta.json["devocionais"]))
        self.assertTrue(all(item["leitura"] for item in resposta.json["devocionais"]))

    def test_oferece_autoajuda_com_foco_em_fe(self):
        from chatbot import responder

        resposta = responder("quero ler Caminho da Fé")
        self.assertIn("Provérbios 3:5-6", resposta)
        self.assertIn("Pratique:", resposta)

    def test_oferece_estudo_do_apocalipse(self):
        from chatbot import responder

        resposta = responder("quero estudar o Apocalipse")
        self.assertIn("Contexto:", resposta)
        self.assertIn("Apocalipse 21:1-5", resposta)
        self.assertIn("não ao medo", resposta)

    def test_recusa_assuntos_fora_da_biblia_e_da_fe(self):
        from chatbot import responder

        resposta = responder("qual é a previsão do tempo hoje?")
        self.assertEqual(
            resposta,
            "Posso ajudar somente com perguntas sobre a Bíblia, fé cristã, oração e vida espiritual.",
        )

    def test_continua_respondendo_sobre_fe(self):
        from chatbot import responder

        resposta = responder("como fortalecer minha fé em Deus?")
        self.assertIn("Fé", resposta)

    def test_responde_perguntas_gerais_da_biblia_sem_bloquear(self):
        from chatbot import responder

        resposta = responder("qual é o sentido da vida segundo a Bíblia?")
        self.assertIn("sentido", resposta.lower())
        self.assertIn("Deus", resposta)

        resposta = responder("quero ver a Bíblia de Gênesis ao Apocalipse")
        self.assertIn("Gênesis", resposta)
        self.assertIn("Apocalipse", resposta)
        self.assertIn("66", resposta)

    def test_responder_usa_ia_para_perguntas_biblicas(self):
        import chatbot

        original = getattr(chatbot, "responder_com_ia", None)
        chatbot.responder_com_ia = lambda pergunta: "Resposta da IA para estudo bíblico." if "medo" in pergunta else None

        try:
            resposta = chatbot.responder("o que a bíblia diz sobre o medo?")
            self.assertEqual(resposta, "Resposta da IA para estudo bíblico.")
        finally:
            if original is None:
                delattr(chatbot, "responder_com_ia")
            else:
                chatbot.responder_com_ia = original

    def test_chat_usa_ia_para_perguntas_biblicas(self):
        import app as app_module

        original = app_module.responder_com_ia
        app_module.responder_com_ia = lambda pergunta: "Resposta da IA via rota do chat."

        try:
            resposta = app_module.app.test_client().post("/chat", json={"mensagem": "o que a bíblia diz sobre o medo?"})
            self.assertEqual(resposta.status_code, 200)
            self.assertEqual(resposta.json["resposta"], "Resposta da IA via rota do chat.")
        finally:
            app_module.responder_com_ia = original

    def test_chat_prioriza_versiculo_do_banco_local(self):
        import app as app_module

        original = app_module.responder_com_ia
        app_module.responder_com_ia = lambda pergunta: "Resposta da IA."

        try:
            resposta = app_module.app.test_client().post(
            "/chat",
            json={"mensagem": "João 3:16"},
            )
            self.assertEqual(resposta.status_code, 200)
            self.assertIn("João 3:16", resposta.json["resposta"])
            self.assertIn("Porque Deus amou o mundo", resposta.json["resposta"])
        finally:
            app_module.responder_com_ia = original

    def test_chat_destaca_versiculo_em_resposta_estruturada(self):
        import app as app_module

        resposta = app_module.app.test_client().post(
            "/chat",
            json={"mensagem": "João 3:16"},
        )
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(
            resposta.json["destaque"]["referencia"],
            "João 3:16",
        )
        self.assertIn("Porque Deus amou o mundo", resposta.json["destaque"]["texto"])

    def test_reconhece_termo_biblico_isolado(self):
        from ia_gemini import pergunta_no_escopo, resposta_termo_biblico

        self.assertTrue(pergunta_no_escopo("arca"))
        self.assertTrue(pergunta_no_escopo("aliança"))
        self.assertFalse(pergunta_no_escopo("tecnologia"))
        self.assertIn("Gênesis", resposta_termo_biblico("arca"))

    def test_gera_sermao_com_tema(self):
        from ia_gemini import gerar_sermao

        sermao = gerar_sermao("fé")
        self.assertIn("fé", sermao.lower())
        self.assertIn("introdução", sermao.lower())

    def test_busca_versiculo_no_banco_local(self):
        from chatbot import buscar_versiculo

        resposta = buscar_versiculo("João 3:16")
        self.assertIn("João 3:16", resposta)
        self.assertIn("Porque Deus amou o mundo", resposta)

    def test_prompt_ia_pede_versiculos_e_profundidade_biblica(self):
        import os

        import ia_gemini

        class FakeResponse:
            text = "Resposta com contexto bíblico e versículos."

        class FakeClient:
            def __init__(self, api_key):
                self.api_key = api_key

            def models(self):
                return self

            def generate_content(self, model, contents):
                self.model = model
                self.contents = contents
                return FakeResponse()

        antigo = os.environ.get("GEMINI_API_KEY")
        os.environ["GEMINI_API_KEY"] = "fake-key"
        original_client = ia_gemini.genai.Client
        ia_gemini.genai.Client = FakeClient
        try:
            ia_gemini.responder_com_ia("o que a bíblia diz sobre a fé?")
            prompt = ia_gemini.INSTRUCOES.lower()
            self.assertIn("versículo", prompt)
            self.assertIn("contexto bíblico", prompt)
            self.assertIn("aplicação prática", prompt)
        finally:
            if antigo is None:
                os.environ.pop("GEMINI_API_KEY", None)
            else:
                os.environ["GEMINI_API_KEY"] = antigo
            ia_gemini.genai.Client = original_client

    def test_registra_pergunta_e_resposta_no_banco(self):
        from database import registrar_resposta, listar_respostas

        pergunta = "qual é a mensagem de Gênesis?"
        resposta = "Gênesis fala sobre a criação e a história dos patriarcas."

        registrar_resposta(pergunta, resposta, categoria="biblia")
        registros = listar_respostas(limit=0)
        self.assertTrue(any(item["pergunta"] == pergunta for item in registros))


if __name__ == "__main__":
    unittest.main()
