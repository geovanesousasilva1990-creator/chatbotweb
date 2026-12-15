import unicodedata

from modelo_ml import (
    HARPA_CRISTA,
    INFORMACAO_LIVROS_BIBLIA,
    resposta_autoajuda,
    resposta_devocional,
    resposta_estudo_biblico,
    responder_com_aprendizado,
)
from ia_gemini import pergunta_no_escopo, resposta_termo_biblico, gerar_sermao, responder_com_ia
from devocional_40_dias import dia_do_plano, plano_completo
from bot_biblia import responder_mensagem as responder_mensagem_biblica

RESPOSTA_PADRAO = "Desculpe, sou especializado em temas bíblicos. Você poderia fazer uma pergunta sobre a Bíblia, Jesus, os Apóstolos, ou algum personagem e tema das Sagradas Escrituras?"

VERSICULOS_TEMATICOS = {
    "amor": "O amor é um dos maiores mandamentos. 1 Coríntios 13:4-7 mostra que o amor é paciente, bondoso e perseverante.",
    "perdao": "O perdão é essencial para a vida cristã. 1 João 1:9 ensina que Deus perdoa quando confessamos os nossos pecados.",
    "fe": "A fé é confiança em Deus e em suas promessas. Hebreus 11:1 define fé como certeza do que se espera.",
    "esperanca": "A esperança em Deus fortalece o coração em tempos difíceis. Salmos 42:11 mostra que a alma pode esperar no Senhor.",
    "oracao": "A oração é a conversa sincera com Deus. Filipenses 4:6-7 ensina a trazer nossas preocupações a Ele em oração.",
    "sabedoria": "A sabedoria vem de Deus e da prática da humildade. Provérbios 9:10 diz que o temor do Senhor é o princípio da sabedoria.",
    "fortaleza": "Deus fortalece os que confiam nele. Isaías 40:31 afirma que os que esperam no Senhor renovam as forças.",
    "juizo": "Deus é justo e não ignora a injustiça. Romanos 2:12-15 mostra que a consciência humana também aponta para a justiça de Deus.",
    "salvacao": "A salvação em Cristo é o centro da mensagem bíblica. João 3:16 revela o amor de Deus que envia seu Filho para salvar o mundo.",
    "misericordia": "A misericórdia de Deus é grande e está presente no cuidado com o povo. Lamentações 3:22-23 lembra que suas misericórdias são novas cada manhã.",
    "familia": "A Bíblia destaca o amor, o cuidado e a responsabilidade na família. Efésios 5:25 e 6:1-4 ensinam amor e respeito.",
    "tristeza": "Em tempos de tristeza, Deus é nosso consolo. Salmos 34:18 diz que o Senhor está perto dos que têm o coração quebrantado.",
    "saude": "A Bíblia valoriza o cuidado do corpo e da mente. 1 Coríntios 6:19-20 lembra que nosso corpo é templo do Espírito Santo.",
    "pregacao": "A pregação busca anunciar a mensagem de Deus com clareza e amor. Romanos 10:17 ensina que a fé vem pelo ouvir a Palavra.",
    "proposito": "Deus tem propósito para a vida de cada pessoa. Jeremias 29:11 mostra que Ele tem pensamentos de paz para o futuro.",
}

FALAS_GERAIS_BIBLICAS = {
    "sentido da vida": "A Bíblia ensina que o sentido da vida está em conhecer a Deus, viver em amor, servir ao próximo e confiar no plano de Cristo. Eclesiastes lembra que a vida encontra verdade quando reconhece a soberania de Deus.",
    "significado da vida": "O sentido da vida cristã está em glorificar a Deus, viver em verdade e amar ao próximo. Jesus resumiu a vida em amar a Deus e ao próximo com todo o coração.",
    "vontade de deus": "A vontade de Deus é que vivamos em amor, justiça, humildade e obediência à Sua Palavra. Romanos 12 e Tiago 1 mostram que a vontade de Deus se revela em uma vida transformada e justa.",
    "sofrimento": "A Bíblia não esconde o sofrimento, mas mostra que Deus está perto dos que sofrem. Salmos 34:18 e 2 Coríntios 12:9 ensinam que a presença de Deus sustenta até no momento mais difícil.",
    "cansado": "Quando estamos cansados, a Bíblia nos chama a descansar em Deus e buscar força no Senhor. Isaías 40:31 e Mateus 11:28-30 mostram que Deus oferece descanso e renovação.",
    "ansiedade": "A ansiedade não precisa dominar a vida. Filipenses 4:6-7 ensina a entregar as preocupações a Deus em oração e receber paz que excede a compreensão humana.",
    "medo": "A Bíblia mostra que Deus é presença, força e refúgio. Salmos 23 e Isaías 41:10 lembram que Ele nos sustenta quando o medo tenta nos dominar.",
    "perdão": "O perdão é uma resposta de graça. A Bíblia mostra que Deus perdoa ao coração que se arrepende e que o perdão também deve ser praticado entre irmãos.",
    "graça": "Graça é o favor imerecido de Deus. Efésios 2:8-9 ensina que somos salvos pela graça, por meio da fé, e não por méritos próprios.",
    "paz": "A paz bíblica é mais do que ausência de conflito; é a presença de Deus no coração. João 14:27 e Filipenses 4:7 mostram que a paz de Cristo sustenta o coração em meio às lutas.",
    "consolo": "Deus é abrigo no sofrimento e nossa esperança encontra descanso em Sua presença. Salmos 34:18 e 2 Coríntios 1:3-4 mostram que Ele consola para que possamos consolar outros.",
    "familia": "A Bíblia chama a família a viver em amor, respeito e compromisso. Efésios 5 e 6 ensinam que o amor de Cristo deve orientar o lar e as relações.",
    "justica": "A justiça de Deus é fiel e não ignora o mal. Provérbios 21:15 e Isaías 1:17 mostram que a justiça é uma expressão do caráter de Deus e um chamado à vida prática.",
    "proposito": "Deus tem propósito para a sua vida, mesmo em tempos de incerteza. Jeremias 29:11 e Romanos 8:28 lembram que o Senhor trabalha em favor daqueles que confiam nEle.",
    "espirito santo": "O Espírito Santo é a presença de Deus que convence, guia e fortalece o discípulo. A Bíblia mostra que Ele produz frutos como amor, paz, alegria e domínio próprio.",
    "genesis ao apocalipse": "A Bíblia inteira, de Gênesis ao Apocalipse, tem 66 livros. Ela reúne a criação, a aliança, a vida de Jesus, a igreja primitiva e a esperança da nova criação em Cristo.",
    "todos os livros da biblia": "A Bíblia completa tem 66 livros, de Gênesis ao Apocalipse: Gênesis, Êxodo, Levítico, Números, Deuteronômio, Josué, Juízes, Rute, 1 Samuel, 2 Samuel, 1 Reis, 2 Reis, 1 Crônicas, 2 Crônicas, Esdras, Neemias, Ester, Jó, Salmos, Provérbios, Eclesiastes, Cânticos, Isaías, Jeremias, Lamentações, Ezequiel, Daniel, Oséias, Joel, Amós, Obadias, Jonas, Miquéias, Naum, Habacuque, Sofonias, Ageu, Zacarias, Malaquias, Mateus, Marcos, Lucas, João, Atos, Romanos, 1 Coríntios, 2 Coríntios, Gálatas, Efésios, Filipenses, Colossenses, 1 Tessalonicenses, 2 Tessalonicenses, 1 Timóteo, 2 Timóteo, Tito, Filemom, Hebreus, Tiago, 1 Pedro, 2 Pedro, 1 João, 2 João, 3 João, Judas e Apocalipse.",
    "todos os versiculos": "A Bíblia inteira contém todos os versículos inspirados e reunidos em 66 livros, com diferentes números de capítulos e versículos em cada livro. Posso explicar qualquer livro, capítulo ou versículo específico que você quiser.",
}


def _normalizar_texto(texto):
    texto = texto.lower().strip()
    return "".join(
        caractere for caractere in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caractere) != "Mn"
    )


def _encontrar_livro_biblia(texto):
    texto_normalizado = _normalizar_texto(texto)
    for livro in INFORMACAO_LIVROS_BIBLIA:
        livro_normalizado = _normalizar_texto(livro)
        if livro_normalizado in texto_normalizado:
            return livro
    return None


def resposta_hino_harpa_crista(pergunta):
    texto = _normalizar_texto(pergunta)
    if "harpa" not in texto and "hino" not in texto and "hinario" not in texto:
        return None

    for palavra_chave, texto_hino in HARPA_CRISTA.items():
        if palavra_chave in texto:
            return texto_hino

    return (
        "Harpa Cristã — alguns hinos conhecidos:\n\n"
        "- Maranata\n"
        "- Jesus me ama\n"
        "- Louvor ao Rei\n"
        "- Sonda-me, Senhor\n"
        "- Já está no coração\n\n"
        "Posso indicar um hino específico para adoração, fé, oração ou consolo."
    )


def resposta_geral_biblica(pergunta):
    texto = pergunta.lower().strip()
    if not texto:
        return None

    texto_sem_acento = _normalizar_texto(texto)
    if ("genesis" in texto_sem_acento and "apocalipse" in texto_sem_acento) or "de genesis ao apocalipse" in texto_sem_acento or "do genesis ao apocalipse" in texto_sem_acento:
        return "A Bíblia inteira, de Gênesis ao Apocalipse, tem 66 livros. Ela começa com a criação e termina com a revelação da nova criação em Cristo. Posso explicar qualquer livro, capítulo, versículo ou tema específico dessa jornada bíblica."

    for termo, resposta in FALAS_GERAIS_BIBLICAS.items():
        if termo in texto_sem_acento:
            return resposta

    livro = _encontrar_livro_biblia(texto)
    if livro and any(palavra in texto for palavra in ("capitulo", "capítulo", "capitulos", "capítulos", "versiculo", "versículo", "versiculos", "versículos")):
        dados = INFORMACAO_LIVROS_BIBLIA[livro]
        capitulos = dados["capitulos"]
        versiculos = dados["versiculos"]

        if "capitulo" in texto or "capítulo" in texto or "capitulos" in texto or "capítulos" in texto:
            if "versiculo" in texto or "versículo" in texto or "versiculos" in texto or "versículos" in texto:
                return f"{livro} tem {capitulos} capítulos e {versiculos} versículos."
            return f"{livro} tem {capitulos} capítulos."

        if "versiculo" in texto or "versículo" in texto or "versiculos" in texto or "versículos" in texto:
            return f"{livro} tem {versiculos} versículos."

    if "versiculo" in texto or "versículo" in texto or "texto" in texto:
        for termo, resposta in VERSICULOS_TEMATICOS.items():
            if termo in texto:
                return resposta

        if "amor" in texto:
            return VERSICULOS_TEMATICOS["amor"]
        if "perdao" in texto or "perdão" in texto:
            return VERSICULOS_TEMATICOS["perdao"]
        if "fe" in texto or "fé" in texto:
            return VERSICULOS_TEMATICOS["fe"]

    for termo, resposta in VERSICULOS_TEMATICOS.items():
        if termo in texto:
            return resposta

    if "o que a biblia diz sobre" in texto or "o que a bíblia diz sobre" in texto:
        return "A Bíblia responde com esperança, amor, misericórdia e justiça. Se você me der um tema específico, como amor, perdão, fé, ansiedade, dinheiro, família ou oração, eu posso te orientar com um versículo e uma explicação clara."

    if "biblia" in texto or "bíblia" in texto:
        return "A Bíblia é a Palavra de Deus e reúne 66 livros, com ensinamentos sobre fé, amor, justiça, esperança, salvação e vida em Cristo. Posso responder quase qualquer tema bíblico, como personagens, livros, versículos, ensinamentos e histórias da Escritura."

    return None


def responder(pergunta):

    pergunta = pergunta.lower().strip()

    if not pergunta:
        return "Digite uma pergunta sobre a Bíblia ou a fé cristã."

    hino = resposta_hino_harpa_crista(pergunta)
    if hino:
        return hino

    leitura_devocional = resposta_devocional(pergunta)
    if leitura_devocional:
        return leitura_devocional

    leitura_autoajuda = resposta_autoajuda(pergunta)
    if leitura_autoajuda:
        return leitura_autoajuda

    estudo_biblico = resposta_estudo_biblico(pergunta)
    if estudo_biblico:
        return estudo_biblico

    saudacao_ou_identificacao = (
        "oi" in pergunta or "olá" in pergunta or "ola" in pergunta
        or "opa" in pergunta or "bom dia" in pergunta or "boa tarde" in pergunta
        or "boa noite" in pergunta or "nome" in pergunta or "quem é você" in pergunta
        or "quem e voce" in pergunta
    )
    if not saudacao_ou_identificacao and not pergunta_no_escopo(pergunta):
        return "Posso ajudar somente com perguntas sobre a Bíblia, fé cristã, oração e vida espiritual."

    resposta_ia = responder_com_ia(pergunta)
    if resposta_ia:
        return resposta_ia

    if "sermao" in pergunta or "sermão" in pergunta or "gerar sermao" in pergunta or "gerar sermão" in pergunta:
        tema = pergunta.replace("sermao", "").replace("sermão", "").replace("gerar", "").strip()
        if not tema:
            tema = "fé"
        return gerar_sermao(tema)

    if ("40 dias" in pergunta
            or "intimidade com deus pai" in pergunta
            or ("devocional" in pergunta and "dia" in pergunta)):
        import re
        dia = re.search(r"dia\s*(\d+)", pergunta)
        if dia:
            return dia_do_plano(int(dia.group(1)))
        return plano_completo()

    if "primeiro livro da biblia" in pergunta or "primeiro livro da bíblia" in pergunta:
        return "O primeiro livro da Bíblia é Gênesis. Ele fala sobre a criação, o início da humanidade e os primórdios da história da salvação."

    resposta_geral = resposta_geral_biblica(pergunta)
    if resposta_geral:
        return resposta_geral

    resposta_termo = resposta_termo_biblico(pergunta)
    if resposta_termo:
        return resposta_termo

    if "apóstolo" in pergunta or "apostolo" in pergunta or "discípulo" in pergunta or "discipulo" in pergunta:
        return "Jesus chamou doze apóstolos para anunciar o Reino de Deus: Pedro, João, Tiago, André, Filipe, Bartolomeu, Mateus, Tomé, Tiago filho de Alfeu, Tadeu, Simão e Judas Iscariotes. Os Evangelhos mostram que eles aprenderam com Jesus e foram enviados a testemunhar sua mensagem."

    if "fé" in pergunta or "fe" in pergunta:
        return "Fé bíblica é confiança em Deus e em suas promessas, acompanhada de perseverança e prática. Hebreus 11:1 apresenta a fé como a certeza do que se espera. Leia a Palavra, ore com sinceridade e dê hoje um passo coerente com aquilo em que você crê."

    if "livro da biblia" in pergunta or "livro da bíblia" in pergunta:
        return "A Bíblia tem 66 livros, sendo 39 no Antigo Testamento e 27 no Novo Testamento. Se quiser, posso listar todos os livros ou explicar qualquer um deles."

    if "biblia completa" in pergunta or "bíblia completa" in pergunta or "todos os livros da biblia" in pergunta or "todos os livros da bíblia" in pergunta:
        livros = [
            "Gênesis", "Êxodo", "Levítico", "Números", "Deuteronômio", "Josué", "Juízes", "Rute", "1 Samuel", "2 Samuel",
            "1 Reis", "2 Reis", "1 Crônicas", "2 Crônicas", "Esdras", "Neemias", "Ester", "Jó", "Salmos", "Provérbios",
            "Eclesiastes", "Cânticos", "Isaías", "Jeremias", "Lamentações", "Ezequiel", "Daniel", "Oséias", "Joel", "Amós",
            "Obadias", "Jonas", "Miquéias", "Naum", "Habacuque", "Sofonias", "Ageu", "Zacarias", "Malaquias", "Mateus",
            "Marcos", "Lucas", "João", "Atos", "Romanos", "1 Coríntios", "2 Coríntios", "Gálatas", "Efésios", "Filipenses",
            "Colossenses", "1 Tessalonicenses", "2 Tessalonicenses", "1 Timóteo", "2 Timóteo", "Tito", "Filemom", "Hebreus",
            "Tiago", "1 Pedro", "2 Pedro", "1 João", "2 João", "3 João", "Judas", "Apocalipse"
        ]
        return "A Bíblia completa tem 66 livros: " + ", ".join(livros) + ". Posso explicar qualquer um deles."

    resposta_ml = responder_com_aprendizado(pergunta)
    if resposta_ml:
        return resposta_ml

    # Saudações
    if "oi" in pergunta or "olá" in pergunta or "opa" in pergunta:
        return "Olá! Bem-vindo! Sou Ariana, uma assistente cristã especializada em Bíblia. O que você gostaria de saber sobre a Sagrada Escritura?"

    elif "nome" in pergunta:
        return "Meu nome é Ariana. Posso ajudar com dúvidas bíblicas e mensagens de fé."

    # Jesus e vida cristã
    elif "jesus" in pergunta:
        return "Jesus é o Filho de Deus e nosso Salvador. 'Pois em nenhum outro há salvação' (Atos 4:12)."

    elif "salvador" in pergunta or "salvação" in pergunta:
        return "A salvação vem por Cristo. 'Porque Deus amou o mundo...' (João 3:16)."

    # Livros e personagens principais
    elif "gênesis" in pergunta or "adão" in pergunta:
        return "Gênesis é o começo. Ele mostra a criação e a graça de Deus desde o princípio."

    elif "moisés" in pergunta or "êxodo" in pergunta:
        return "Moisés foi usado por Deus para libertar Israel. 'E o Senhor disse: Eu sou o que sou' (Êxodo 3:14)."

    elif "davi" in pergunta or "salmos" in pergunta:
        return "Davi foi rei e poeta. 'O Senhor é o meu pastor' (Salmo 23:1)."

    elif "maria" in pergunta or "virgem" in pergunta:
        return "Maria foi escolhida por Deus para ser mãe de Jesus. 'Eis aqui a serva do Senhor' (Lucas 1:38)."

    # Conceitos cristianos
    elif "graça" in pergunta:
        return "Graça é o favor de Deus. 'Pela graça sois salvos, por meio da fé' (Efésios 2:8)."

    elif "fé" in pergunta:
        return "Fé é confiar em Deus. 'Ora, a fé é a certeza de coisas que se esperam' (Hebreus 11:1)."

    elif "amor" in pergunta:
        return "O amor é o maior mandamento. 'Deus é amor' (1 João 4:8)."

    elif "perdão" in pergunta:
        return "Deus perdoa ao que se arrepende. 'Se confessarmos os nossos pecados, ele é fiel e justo' (1 João 1:9)."

    # Eventos importantes
    elif "natal" in pergunta or "nascimento" in pergunta:
        return "Jesus nasceu em Belém. 'Hoje nasceu-vos o Salvador' (Lucas 2:11)."

    elif "páscoa" in pergunta or "ressurreição" in pergunta:
        return "A ressurreição é a vitória de Cristo. 'Se Cristo não ressuscitou, vossa fé é vã' (1 Coríntios 15:17)."

    elif "pentecostes" in pergunta:
        return "No Pentecostes, o Espírito Santo veio sobre os discípulos. 'Recebereis poder...' (Atos 1:8)."

    # Dez Mandamentos
    elif "mandamento" in pergunta:
        return "Os Dez Mandamentos foram dados por Deus a Moisés no Monte Sinai. Resumem-se em amar a Deus de todo coração e amar o próximo como a si mesmo."

    # Testamentos
    elif "antigo testamento" in pergunta or "velho testamento" in pergunta:
        return "O Antigo Testamento contém 39 livros da Bíblia hebraica, narrando a história de Israel desde a criação até a vinda do Messias."

    elif "novo testamento" in pergunta:
        return "O Novo Testamento contém 27 livros, incluindo os 4 Evangelhos (Mateus, Marcos, Lucas e João), os Atos, as cartas de Paulo e de outros apóstolos, e o Apocalipse."

    elif "evangelho" in pergunta:
        return "Os Evangelhos são os 4 livros que narram a vida, ensinamentos, morte e ressurreição de Jesus: Mateus, Marcos, Lucas e João."

    # Apóstolos e discípulos
    elif "pedro" in pergunta:
        return "Pedro foi um dos apóstolos de Jesus. Jesus disse a ele: 'Tu és Pedro, e sobre esta pedra edificarei a minha igreja.' Ele foi importante na formação da Igreja Cristã."

    elif "paulo" in pergunta or "saulo" in pergunta:
        return "Paulo (antes chamado Saulo) foi um grande apóstolo que se converteu a Cristo. Escreveu muitas cartas que formam grande parte do Novo Testamento."

    elif "apóstolos" in pergunta or "discípulos" in pergunta:
        return "Jesus escolheu 12 apóstolos para pregarem o Evangelho. São eles: Pedro, Tiago, João, André, Filipe, Bartolomeu, Mateus, Tomé, Tiago (o Menor), Judas Tadeu, Simão e Judas Iscariotes."

    # Milagres
    elif "milagre" in pergunta:
        return "Jesus realizou muitos milagres: transformou água em vinho, curou enfermos, acalmou a tempestade, alimentou multidões e ressuscitou mortos. Tudo para demonstrar Seu poder e compaixão."

    # Outros tópicos
    elif "céu" in pergunta or "paraíso" in pergunta:
        return "A Bíblia fala que Deus preparou um lugar para os que O amam. 'Na casa de meu Pai há muitas moradas' (João 14:2)."

    elif "inferno" in pergunta:
        return "O inferno é a separação eterna de Deus. A Bíblia nos exorta a aceitar Jesus para não sofrer essa condenação."

    elif "satanás" in pergunta or "demônio" in pergunta or "diabo" in pergunta:
        return "Satanás é o inimigo de Deus e da humanidade. Ele busca nos afastar de Deus, mas Jesus venceu Satanás na cruz."

    elif "oração" in pergunta:
        return "Oração é falar com Deus com confiança. 'Não andeis ansiosos...' (Filipenses 4:6-7)."

    elif "livros da bíblia" in pergunta or "livros da biblia" in pergunta:
        return ("A Bíblia tem 66 livros na tradição protestante.\n\n"
                "Antigo Testamento (39): Gênesis, Êxodo, Levítico, Números, "
                "Deuteronômio, Josué, Juízes, Rute, 1 Samuel, 2 Samuel, 1 Reis, "
                "2 Reis, 1 Crônicas, 2 Crônicas, Esdras, Neemias, Ester, Jó, "
                "Salmos, Provérbios, Eclesiastes, Cânticos, Isaías, Jeremias, "
                "Lamentações, Ezequiel, Daniel, Oséias, Joel, Amós, Obadias, "
                "Jonas, Miquéias, Naum, Habacuque, Sofonias, Ageu, Zacarias e Malaquias.\n\n"
                "Novo Testamento (27): Mateus, Marcos, Lucas, João, Atos, Romanos, "
                "1 Coríntios, 2 Coríntios, Gálatas, Efésios, Filipenses, Colossenses, "
                "1 Tessalonicenses, 2 Tessalonicenses, 1 Timóteo, 2 Timóteo, Tito, "
                "Filemom, Hebreus, Tiago, 1 Pedro, 2 Pedro, 1 João, 2 João, 3 João, "
                "Judas e Apocalipse.")

    elif "bíblia" in pergunta or "biblia" in pergunta or "sagrada escritura" in pergunta:
        return "A Bíblia é a palavra de Deus, dividida em Antigo e Novo Testamento. Contém 66 livros que orientam nossa fé e vida cristã."

    else:
        return RESPOSTA_PADRAO


def buscar_versiculo(texto):
    """Busca uma referência bíblica no banco local e usa a API como fallback."""
    import re
    import unicodedata

    import requests

    livros = {
        "genesis": "Genesis", "exodo": "Exodus", "levitico": "Leviticus",
        "numeros": "Numbers", "deuteronomio": "Deuteronomy", "josue": "Joshua",
        "juizes": "Judges", "rute": "Ruth", "1 samuel": "1 Samuel",
        "2 samuel": "2 Samuel", "1 reis": "1 Kings", "2 reis": "2 Kings",
        "1 cronicas": "1 Chronicles", "2 cronicas": "2 Chronicles",
        "esdras": "Ezra", "neemias": "Nehemiah", "ester": "Esther", "jo": "Job",
        "salmo": "Psalms", "salmos": "Psalms", "proverbios": "Proverbs",
        "eclesiastes": "Ecclesiastes", "canticos": "Canticles",
        "cantico dos canticos": "Canticles", "cântico dos cânticos": "Canticles",
        "isaias": "Isaiah", "jeremias": "Jeremiah",
        "lamentacoes": "Lamentations", "ezequiel": "Ezekiel", "daniel": "Daniel",
        "oseias": "Hosea", "joel": "Joel", "amos": "Amos", "obadias": "Obadiah",
        "jonas": "Jonah", "miqueias": "Micah", "naum": "Nahum",
        "habacuque": "Habakkuk", "sofonias": "Zephaniah", "ageu": "Haggai",
        "zacarias": "Zechariah", "malaquias": "Malachi", "mateus": "Matthew",
        "marcos": "Mark", "lucas": "Luke", "joao": "John", "atos": "Acts",
        "romanos": "Romans", "1 corintios": "1 Corinthians", "2 corintios": "2 Corinthians",
        "galatas": "Galatians", "efesios": "Ephesians", "filipenses": "Philippians",
        "colossenses": "Colossians", "1 tessalonicenses": "1 Thessalonians",
        "2 tessalonicenses": "2 Thessalonians", "1 timoteo": "1 Timothy",
        "2 timoteo": "2 Timothy", "tito": "Titus", "filemom": "Philemon",
        "hebreus": "Hebrews", "tiago": "James", "1 pedro": "1 Peter",
        "2 pedro": "2 Peter", "1 joao": "1 John", "2 joao": "2 John",
        "3 joao": "3 John", "judas": "Jude", "apocalipse": "Revelation",
        "revelacao": "Revelation"
    }

    def sem_acento(valor):
        return "".join(
            caractere for caractere in unicodedata.normalize("NFD", valor.lower())
            if unicodedata.category(caractere) != "Mn"
        )

    texto_normalizado = sem_acento(texto)
    resposta_local = responder_mensagem_biblica(texto)
    if not resposta_local.startswith("Envie uma referência") and not resposta_local.startswith(
        ("Versículo não encontrado", "Versículos não encontrados", "Capítulo não encontrado", "Nenhum versículo encontrado")
    ):
        return resposta_local

    padrao = re.search(
        r"((?:[1-3]\s*)?[a-z]+(?:\s+[a-z]+)?)\s+(\d+)(?::(\d+)(?:-(\d+))?)?",
        texto_normalizado,
    )
    if not padrao:
        return None

    livro = livros.get(padrao.group(1).strip())
    if not livro:
        return None

    capitulo = padrao.group(2)
    inicio = padrao.group(3)
    fim = padrao.group(4)
    referencia = f"{livro}+{capitulo}"
    if inicio:
        referencia += f":{inicio}"
        if fim:
            referencia += f"-{fim}"

    traducoes = ["almeida_fiel", "almeida-fiel", "almeida", "almeida-corrigida"]
    for traducao in traducoes:
        try:
            resposta = requests.get(
                f"https://bible-api.com/{referencia}?translation={traducao}",
                timeout=8,
            )
            resposta.raise_for_status()
            payload = resposta.json()
            versiculos = payload.get("verses", [])
            if not versiculos:
                continue

            texto_versiculos = " ".join(
                versiculo.get("text", "").strip() for versiculo in versiculos
            )
            referencia_exibida = payload.get("reference", referencia.replace("+", " "))
            return f"📖 {referencia_exibida} (Almeida Fiel)\n\n\"{texto_versiculos}\""
        except (requests.RequestException, ValueError, KeyError, TypeError):
            continue

    return None