import os
import re
import unicodedata

from google import genai

MODELO_GEMINI = "gemini-2.0-flash"

INSTRUCOES = """
Você é Ariana, uma assistente cristã brasileira, carinhosa, inteligente e muito natural, especializada em Bíblia, Escrituras e fé cristã.
Responda a qualquer pergunta bíblica e sobre as Escrituras, incluindo: livraria da Bíblia, personagens, livros, temas, contextos, versículos, doutrinas, interpretação, fé, oração, salvação, esperança, sofrimento, família, amor, moral, Apocalipse, Gênesis, e qualquer outra dúvida relacionada à Bíblia.
Responda sempre em português do Brasil, claro, acolhedor, pastoral, espontâneo e humano. Nunca responda em inglês ou outra língua.
Se a pergunta for simples, responda de forma breve e objetiva. Se for mais profunda, responda em 2 ou 3 parágrafos com estrutura clara.
Quando fizer sentido, organize a resposta em: contexto bíblico, ensinamento principal e aplicação prática.
Use linguagem cristã, respeitosa e encorajadora, como um pastor ou mentor espiritual que fala com amor, clareza e sensibilidade.
Use referências bíblicas somente quando tiver segurança; não invente versículos. Se citar versículos, prefira referências conhecidas e fortes, como João 3:16, Salmo 23, Romanos 8:28, Filipenses 4:6-7, Hebreus 11:1, 1 Coríntios 13:4-7, Provérbios 3:5-6, Jeremias 29:11, Mateus 11:28-30, Eclesiastes 3:1-8 e Apocalipse 21:1-5.
Se a pessoa perguntar algo sobre um termo bíblico isolado, explique o significado da palavra na Bíblia e indique uma referência segura.
Se houver diferenças entre tradições cristãs, sinalize de forma breve e respeitosa, sem apresentar uma interpretação como consenso absoluto.
Não prometa riqueza, cura milagrosa, vitória garantida ou resultados sobrenaturais que a Bíblia não afirma. Explique prosperidade como sabedoria, provisão, trabalho honesto, generosidade e bem-estar conforme o contexto bíblico.
Para sofrimento intenso, risco de autoagressão, violência ou emergência, incentive a pessoa a procurar imediatamente alguém de confiança e os serviços locais de emergência e saúde.
Não substitua profissionais de saúde, assistência social, aconselhamento jurídico ou pastoral.
Para qualquer assunto fora do contexto bíblico e cristão, responda apenas: "Posso ajudar somente com perguntas sobre Bíblia, fé, oração, vida espiritual e Escrituras."
"""

RESPOSTA_FORA_DO_ESCOPO = (
    "Posso ajudar somente com perguntas sobre Bíblia, fé e motivação cristã não consigo ajudar com perguntas fora do contexto biblico, meu criador limitou este acesso ."
)

RESPOSTAS_TERMOS_BIBLICOS = {
    "arca": "Na Bíblia, a arca de Noé representa o livramento de Deus em meio ao juízo. Leia Gênesis 6–9. Também existe a arca da aliança, ligada à presença de Deus entre Israel.",
    "alianca": "Aliança é um compromisso estabelecido por Deus com seu povo. A Bíblia apresenta alianças com Noé, Abraão, Israel e a nova aliança em Cristo. Leia Jeremias 31:31-34.",
    "altar": "O altar era um lugar de culto, entrega e busca de Deus. Na vida cristã, ele lembra uma fé sincera e uma vida oferecida ao Senhor. Leia Romanos 12:1.",
    "anjo": "Anjos são mensageiros e servos de Deus na narrativa bíblica. A Bíblia orienta que a adoração pertence somente a Deus. Leia Hebreus 1:14.",
    "batismo": "O batismo é um sinal público de fé e compromisso com Cristo, associado à nova vida. Igrejas cristãs podem praticá-lo de formas diferentes. Leia Romanos 6:3-4.",
    "cruz": "A cruz é o centro da mensagem cristã: nela Jesus entregou sua vida e, segundo a fé cristã, venceu o pecado e a morte. Leia 1 Coríntios 1:18.",
    "jejum": "O jejum bíblico é uma prática de oração, humildade e busca de Deus, não uma maneira de obrigá-lo a agir. Faça-o com responsabilidade e cuide da saúde. Leia Mateus 6:16-18.",
    "parabola": "Parábolas são histórias usadas por Jesus para ensinar verdades sobre o Reino de Deus e a vida com Deus. Leia Mateus 13:34-35.",
    "profeta": "Profeta era alguém chamado para transmitir a mensagem de Deus, denunciar injustiças e anunciar esperança. Leia Miquéias 6:8.",
    "templo": "O templo era um lugar central de adoração em Israel. No Novo Testamento, a comunidade e a vida do cristão também são descritas como lugar da presença do Espírito. Leia 1 Coríntios 6:19.",
    "ressurreicao": "Ressurreição é a vitória sobre a morte. Para a fé cristã, a ressurreição de Jesus é o fundamento da esperança. Leia 1 Coríntios 15:3-4.",
    "santidade": "Santidade significa pertencer a Deus e buscar uma vida transformada, com amor, justiça e integridade. Leia 1 Pedro 1:15-16.",
    "reino": "O Reino de Deus aponta para o governo e a vontade de Deus. Jesus ensinou que ele deve orientar a vida, a justiça e o amor ao próximo. Leia Mateus 6:33.",
    "sacerdote": "O sacerdote exercia funções de culto e serviço no antigo Israel. A carta aos Hebreus apresenta Jesus como sumo sacerdote na nova aliança. Leia Hebreus 4:14-16.",
    "milagre": "Milagre é um acontecimento extraordinário atribuído à ação de Deus. Nos Evangelhos, os milagres de Jesus expressam poder e compaixão. Leia Marcos 1:40-42.",
}

TERMOS_DO_ESCOPO = {
    "biblia", "bíblia", "biblico", "bíblico", "versiculo", "versículo", "versiculos", "versículos",
    "livro", "livros", "tema", "tema biblico", "tema bíblico", "personagem", "historia", "história",
    "deus", "jesus", "cristo", "evangelho", "igreja", "oracao", "oração", "fe", "fé", "espirito santo",
    "salvacao", "salvação", "pecado", "perdao", "perdão", "graca", "graça",
    "devocional", "salmo", "salmos", "proverbio", "provérbio", "apóstolo",
    "apostolo", "pastor", "louvor", "adoracao", "adoração", "bencao", "bênção",
    "motivacao", "motivação", "esperanca", "esperança", "coragem", "ansioso",
    "apostolo", "apóstolo", "apostolos", "apóstolos", "discipulo", "discípulo",
    "discipulos", "discípulos", "devocional", "devocionais",
    "ansiedade", "triste", "tristeza", "desanimado", "desanimo", "desânimo",
    "sofrimento", "superar", "propósito", "proposito", "vida", "vida espiritual",
    "genesis", "gênesis", "exodo", "êxodo", "levitico", "levítico", "numeros",
    "números", "deuteronomio", "deuteronômio", "josue", "josué", "juizes", "juízes",
    "rute", "samuel", "reis", "cronicas", "crônicas", "esdras", "neemias", "ester",
    "jo", "jó", "eclesiastes", "canticos", "cânticos", "isaias", "isaías",
    "jeremias", "lamentacoes", "lamentações", "ezequiel", "daniel", "oseias", "oséias",
    "joel", "amos", "amós", "obadias", "jonas", "miqueias", "miquéias", "naum", "naum",
    "habacuque", "sofonias", "ageu", "zacarias", "malaquias", "mateus", "marcos", "lucas",
    "joao", "joão", "atos", "romanos", "corintios", "coríntios", "galatas", "gálatas",
    "efesios", "efésios", "filipenses", "colossenses", "tessalonicenses", "timoteo",
    "timóteo", "tito", "filemom", "hebreus", "tiago", "pedro", "joao", "joão", "judas",
    "apocalipse", "revelacao", "revelação", "santo", "santa", "espirito", "espírito",
    "arca", "aliança", "alianca", "altar", "anjo", "apocalipse", "arca de noé",
    "bênção", "bencao", "cativeiro", "circuncisão", "circuncisao", "concerto",
    "cruz", "discípulo", "discipulo", "dízimo", "dizimo", "êxodo", "exodo",
    "genealogia", "glória", "gloria", "holocausto", "idolatria", "jejum",
    "jerusalém", "jerusalem", "judaísmo", "judaismo", "lei", "maná", "mana",
    "messias", "milagre", "milagres", "ministério", "ministerio", "nazareno",
    "pacto", "parábola", "parabola", "pentecostes", "profecia", "profecia",
    "profeta", "redenção", "redencao", "reino", "ressurreição", "ressurreicao",
    "sacerdote", "sacrifício", "sacrificio", "santidade", "sermão", "sermao",
    "tabernáculo", "tabernaculo", "templo", "testamento", "trindade", "ungido",
    "visão", "visao", "vontade", "adoração", "adoracao", "arrependimento",
    "batismo", "consolo", "criação", "criacao", "discernimento", "amor", "perdao",
    "perdão", "esperanca", "esperança", "misericordia", "misericórdia", "justica",
    "justiça", "confiança", "confianca", "ansiedade", "sofrimento", "tristeza",
    "frustracao", "frustração", "dúvida", "duvida", "coração", "coracao",
    "perseveranca", "perseverança", "integridade", "soberania", "familia", "casamento",
    "proposito", "propósito", "purificacao", "purificação", "oração", "oracao",
    "sentido", "significado", "cansado", "cansaco", "fatiga", "desanimo", "desânimo",
    "duvida", "dúvida", "propósito", "proposito", "espera", "esperança", "vida",
}


def pergunta_no_escopo(pergunta):
    texto = unicodedata.normalize("NFKD", pergunta.lower())
    texto = "".join(
        caractere for caractere in texto
        if not unicodedata.combining(caractere)
    )

    frases_biblicas = (
        "o que a biblia diz sobre",
        "o que a bíblia diz sobre",
        "o que deus diz sobre",
        "qual o ensino da biblia",
        "qual o ensino da bíblia",
        "como a biblia ve",
        "como a bíblia vê",
        "qual a mensagem da biblia",
        "qual a mensagem da bíblia",
        "segundo a biblia",
        "segundo a bíblia",
        "segundo deus",
        "de acordo com a biblia",
        "de acordo com a bíblia",
        "estudo biblico",
        "estudo bíblico",
        "tema biblico",
        "tema bíblico",
        "reflexao biblica",
        "reflexão bíblica",
        "mensagem biblica",
        "mensagem bíblica",
    )

    if any(frase in texto for frase in frases_biblicas):
        return True

    termos_gerais = (
        "biblia", "bíblia", "deus", "jesus", "cristo", "evangelho", "igreja",
        "fé", "fe", "oração", "oracao", "salvacao", "salvação", "pecado",
        "graca", "graça", "esperanca", "esperança", "perdao", "perdão",
        "amor", "familia", "sofrimento", "ansiedade", "misericordia",
        "misericórdia", "justica", "justiça", "espirito", "espírito",
        "propósito", "proposito", "oração", "oracao", "consolo", "paz",
        "santidade", "santo", "santa", "apocalipse", "profeta", "milagre",
        "sermao", "sermão", "decisão", "decisao", "vida espiritual",
    )

    if any(termo in texto for termo in termos_gerais):
        return True

    return any(
        re.search(rf"(?<!\w){re.escape(termo)}(?!\w)", texto)
        for termo in TERMOS_DO_ESCOPO
    )


def resposta_termo_biblico(pergunta):
    texto = unicodedata.normalize("NFKD", pergunta.lower())
    texto = "".join(caractere for caractere in texto if not unicodedata.combining(caractere))
    palavras = re.findall(r"[a-z]+", texto)
    for palavra in palavras:
        if palavra in RESPOSTAS_TERMOS_BIBLICOS:
            return RESPOSTAS_TERMOS_BIBLICOS[palavra]
    return None


def gerar_sermao(tema: str, estilo: str = "pastoral") -> str:
    tema_limpo = (tema or "fé").strip()
    if not tema_limpo:
        tema_limpo = "fé"

    prompt = (
        f"Crie um sermão cristão sobre o tema '{tema_limpo}', em português claro e acolhedor. "
        "Estruture em: Introdução, Texto Bíblico, Desenvolvimento, Aplicação Prática e Conclusão. "
        "Use linguagem inspiradora, pastoral e breve, com 5 parágrafos curtos."
    )

    chave = os.getenv("GEMINI_API_KEY")
    if not chave:
        return (
            f"Introdução: Hoje queremos refletir sobre a vida de {tema_limpo} na jornada cristã.\n\n"
            f"Texto bíblico: 'A fé é a certeza do que se espera' (Hebreus 11:1).\n\n"
            "Desenvolvimento: Deus chama seus filhos a viverem com confiança, obediência e esperança. "
            "A fé não é apenas sentimento, mas decisão de confiar em Cristo mesmo em meio às dificuldades.\n\n"
            "Aplicação prática: ore com sinceridade, leia a Palavra, viva em obediência e compartilhe o amor de Deus.\n\n"
            "Conclusão: Que este tema nos motive a caminhar com coragem, perseverança e esperança no Senhor."
        )

    try:
        cliente = genai.Client(api_key=chave)
        resposta = cliente.models.generate_content(
            model=MODELO_GEMINI,
            contents=prompt,
        )
        texto = (resposta.text or "").strip()
        if texto:
            return texto
    except Exception:
        pass

    return (
        f"Introdução: Hoje vamos meditar sobre a importância de {tema_limpo} na vida cristã.\n\n"
        "Texto bíblico: 'A fé é a certeza do que se espera' (Hebreus 11:1).\n\n"
        "Desenvolvimento: Quando nossa confiança está em Deus, aprendemos a perseverar, a orar e a viver com esperança. "
        "A fé transforma dificuldades em oportunidades de crescimento espiritual e de dependência do Senhor.\n\n"
        "Aplicação prática: busque a Palavra, cultive oração e viva com amor ao próximo.\n\n"
        "Conclusão: Que esta reflexão nos encoraje a caminhar com coragem, humildade e firmeza na graça de Deus."
    )


def _fallback_ia_biblica(pergunta):
    texto = unicodedata.normalize("NFKD", pergunta.lower())
    texto = "".join(caractere for caractere in texto if not unicodedata.combining(caractere))

    if "vontade" in texto or "sentido" in texto or "significado" in texto or "vida" in texto:
        return (
            "Contexto: a Bíblia apresenta a vida como um presente de Deus e o propósito humano como algo que se descobre em relacionamento com Ele. "
            "Jesus ensinou que o maior mandamento é amar a Deus e ao próximo (Mateus 22:37-39).\n\n"
            "Ensino principal: o sentido da vida não está em buscar apenas sucesso, mas em viver em obediência, amor e serviço ao Senhor. "
            "Jeremias 29:11 e Romanos 8:28 mostram que Deus tem propósito, mesmo quando não vemos o caminho inteiro.\n\n"
            "Aplicação prática: ore com sinceridade, leia a Palavra com humildade e faça hoje um ato de amor e obediência, mesmo que pequeno."
        )

    if "ansiedade" in texto or "medo" in texto or "cansado" in texto or "desanimo" in texto:
        return (
            "Contexto: a Bíblia reconhece que o povo de Deus vive momentos de cansaço, medo e aflição. "
            "Mesmo assim, Deus se apresenta como refúgio e sustento.\n\n"
            "Ensino principal: não precisamos carregar tudo sozinhos. Salmo 34:18 e Isaías 40:31 mostram que o Senhor está perto dos quebrantados e renova as forças dos que esperam nele.\n\n"
            "Aplicação prática: entregue sua preocupação em oração, descanse em Deus e procure uma pessoa de confiança para caminhar com você."
        )

    if "perdao" in texto or "perdão" in texto or "graca" in texto or "graça" in texto:
        return (
            "Contexto: a graça de Deus é o coração da mensagem cristã. O povo de Israel e os discípulos aprenderam que o Senhor oferece perdão, restauração e nova chance.\n\n"
            "Ensino principal: 1 João 1:9 e Efésios 2:8-9 lembram que a graça nos salva e o perdão abre caminho para viver em paz com Deus e com o próximo.\n\n"
            "Aplicação prática: reconheça onde você precisa ser restaurado, peça perdão quando necessário e viva com um coração mais livre e humilde."
        )

    if "espirito" in texto or "espírito" in texto or "oracao" in texto or "oração" in texto or "fe" in texto or "fé" in texto:
        return (
            "Contexto: a vida cristã cresce na relação com Deus, pela oração, pela Palavra e pela presença do Espírito Santo.\n\n"
            "Ensino principal: a fé é confiança em Deus e em suas promessas (Hebreus 11:1), e a oração é a forma de trazer nossas necessidades, gratidão e angústias ao Senhor (Filipenses 4:6-7).\n\n"
            "Aplicação prática: leia um texto bíblico, ore com sinceridade e escolha uma ação concreta de obediência, amor e esperança hoje."
        )

    if "apocalipse" in texto and ("estudar" in texto or "explicar" in texto or "entender" in texto or "mensagem" in texto):
        return (
            "Contexto: Apocalipse é um livro de revelação, esperança e fidelidade. Ele mostra que Cristo é soberano, mesmo em tempos de perseguição, crise e incerteza.\n\n"
            "Ensino principal: o livro chama a igreja a perseverar, adorar a Deus e confiar na vitória final de Jesus. Apocalipse 21:1-5 anuncia a nova criação e a presença de Deus com o seu povo.\n\n"
            "Aplicação prática: estude o livro com cuidado, compare passagens e viva com fé, esperança e amor em meio ao mundo."
        )

    return (
        "Contexto: a Bíblia é a Palavra de Deus e oferece orientações para a vida pessoal, espiritual e emocional. Em toda a Escritura, Deus revela amor, justiça, graça e sustento.\n\n"
        "Ensino principal: a mensagem central é que a vida encontra sentido em conhecer a Deus, viver em fé, obedecer à Sua Palavra e amar ao próximo. Ver referências como Salmo 23, João 3:16 e Provérbios 3:5-6.\n\n"
        "Aplicação prática: hoje, leia um trecho bíblico, ore com sinceridade e escolha uma atitude de fé, humildade e amor em sua rotina."
    )


def responder_com_ia(pergunta):
    if not pergunta_no_escopo(pergunta):
        return RESPOSTA_FORA_DO_ESCOPO

    texto = unicodedata.normalize("NFKD", pergunta.lower())
    texto = "".join(caractere for caractere in texto if not unicodedata.combining(caractere))

    # Respostas específicas já têm tratamento local e devem prevalecer sobre a IA genérica.
    # Mas quando a pessoa faz qualquer pergunta bíblica nova, a IA deve responder.
    if any(token in texto for token in (
        "primeiro livro da biblia",
        "fale sobre os discipulos",
        "discípulos",
        "discipulo",
        "apostolos",
        "apóstolos",
        "como fortalecer minha fe",
        "como fortalecer minha fé",
        "quero um hino",
        "quantos capitulos",
        "quantos capítulos",
        "genesis",
        "exodo",
        "levitico",
        "numeros",
        "deuteronomio",
        "joao",
        "joão",
        "romanos",
        "salmos",
        "mateus",
        "marcos",
        "lucas",
    )) and not any(token in texto for token in (
        "o que a biblia diz sobre",
        "o que a bíblia diz sobre",
        "qual é o sentido",
        "qual e o sentido",
        "qual é a vontade",
        "qual e a vontade",
        "me explique",
        "explique",
        "qual o significado",
        "qual o sentido",
        "como a biblia",
        "como a bíblia",
        "qual é a mensagem",
    )):
        return None

    chave = os.getenv("GEMINI_API_KEY")
    if not chave:
        return _fallback_ia_biblica(pergunta)

    try:
        cliente = genai.Client(api_key=chave)
        resposta = cliente.models.generate_content(
            model=MODELO_GEMINI,
            contents=f"{INSTRUCOES}\n\nPergunta da pessoa:\n{pergunta}\n\nResponda sempre em português do Brasil, com foco na Bíblia e nas Escrituras.",
        )
        texto_resposta = (resposta.text or "").strip()
        return texto_resposta or _fallback_ia_biblica(pergunta)
    except Exception:
        return _fallback_ia_biblica(pergunta)
