import json
import os
import random
import sqlite3
from pathlib import Path

try:
    import psycopg2
except Exception:
    psycopg2 = None

JSON_DB_PATH = Path(__file__).with_name("banco_respostas_biblicas.json")
SQLITE_DB_PATH = Path(__file__).with_name("respostas_biblicas.db")


def _db_url():
    return os.getenv("DATABASE_URL")


def _connect_sqlite():
    conn = sqlite3.connect(SQLITE_DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _connect_postgres():
    if not psycopg2:
        raise RuntimeError("psycopg2 não instalado. Instale com pip install psycopg2-binary")

    url = _db_url()
    if not url:
        raise RuntimeError("DATABASE_URL não configurada")

    return psycopg2.connect(url)


def _connect_db():
    url = _db_url()
    if url:
        return _connect_postgres()
    return _connect_sqlite()


def _ensure_versiculos_schema():
    conn = _connect_db()
    try:
        if _db_url():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS versiculos (
                        id SERIAL PRIMARY KEY,
                        livro TEXT NOT NULL,
                        capitulo INTEGER NOT NULL,
                        versiculo INTEGER NOT NULL,
                        texto TEXT NOT NULL,
                        UNIQUE (livro, capitulo, versiculo)
                    )
                    """
                )
                cur.execute(
                    "CREATE INDEX IF NOT EXISTS idx_versiculos_referencia "
                    "ON versiculos (livro, capitulo, versiculo)"
                )
            conn.commit()
        else:
            cur = conn.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS versiculos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    livro TEXT NOT NULL,
                    capitulo INTEGER NOT NULL,
                    versiculo INTEGER NOT NULL,
                    texto TEXT NOT NULL,
                    UNIQUE (livro, capitulo, versiculo)
                )
                """
            )
            cur.execute(
                "CREATE INDEX IF NOT EXISTS idx_versiculos_referencia "
                "ON versiculos (livro, capitulo, versiculo)"
            )
            conn.commit()
    finally:
        conn.close()


def importar_biblia(caminho):
    caminho = Path(caminho)
    with caminho.open("r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    if not isinstance(dados, dict):
        raise ValueError("O arquivo JSON deve conter um objeto com os livros da Bíblia.")

    registros = []
    for livro, capitulos in dados.items():
        if not isinstance(livro, str) or not livro.strip() or not isinstance(capitulos, dict):
            raise ValueError("Formato inválido: cada livro deve conter um objeto de capítulos.")
        for capitulo, versiculos in capitulos.items():
            if not isinstance(versiculos, dict):
                raise ValueError(f"Formato inválido: o capítulo {capitulo} de {livro} deve ser um objeto.")
            for numero, texto in versiculos.items():
                if not isinstance(texto, str) or not texto.strip():
                    raise ValueError(f"Texto inválido em {livro} {capitulo}:{numero}.")
                registros.append(
                    (livro.strip(), int(capitulo), int(numero), texto.strip())
                )

    _ensure_versiculos_schema()
    conn = _connect_db()
    placeholder = "%s" if _db_url() else "?"
    try:
        with conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM versiculos")
            cur.executemany(
                "INSERT INTO versiculos (livro, capitulo, versiculo, texto) "
                f"VALUES ({placeholder}, {placeholder}, {placeholder}, {placeholder})",
                registros,
            )
    finally:
        conn.close()

    return len(registros)


def buscar_versiculo_local(livro, capitulo, versiculo):
    _ensure_versiculos_schema()
    conn = _connect_db()
    try:
        cur = conn.cursor()
        placeholder = "%s" if _db_url() else "?"
        cur.execute(
            "SELECT texto FROM versiculos "
            "WHERE LOWER(livro) = LOWER(%s) AND capitulo = %s AND versiculo = %s "
            "LIMIT 1" % (placeholder, placeholder, placeholder),
            (livro.strip(), capitulo, versiculo),
        )
        row = cur.fetchone()
        return row[0] if row else None
    finally:
        conn.close()


def buscar_intervalo_local(livro, capitulo, inicio, fim):
    _ensure_versiculos_schema()
    conn = _connect_db()
    try:
        cur = conn.cursor()
        placeholder = "%s" if _db_url() else "?"
        cur.execute(
            "SELECT versiculo, texto FROM versiculos "
            "WHERE LOWER(livro) = LOWER(%s) AND capitulo = %s "
            "AND versiculo BETWEEN %s AND %s ORDER BY versiculo ASC"
            % (placeholder, placeholder, placeholder, placeholder),
            (livro.strip(), capitulo, inicio, fim),
        )
        return cur.fetchall()
    finally:
        conn.close()


def buscar_capitulo_local(livro, capitulo):
    _ensure_versiculos_schema()
    conn = _connect_db()
    try:
        cur = conn.cursor()
        placeholder = "%s" if _db_url() else "?"
        cur.execute(
            "SELECT versiculo, texto FROM versiculos "
            "WHERE LOWER(livro) = LOWER(%s) AND capitulo = %s "
            "ORDER BY versiculo ASC" % (placeholder, placeholder),
            (livro.strip(), capitulo),
        )
        return cur.fetchall()
    finally:
        conn.close()


def buscar_palavra_local(termo, limite=10):
    _ensure_versiculos_schema()
    conn = _connect_db()
    try:
        cur = conn.cursor()
        placeholder = "%s" if _db_url() else "?"
        cur.execute(
            "SELECT livro, capitulo, versiculo, texto FROM versiculos "
            "WHERE texto LIKE %s LIMIT %s" % (placeholder, placeholder),
            (f"%{termo.strip()}%", limite),
        )
        return cur.fetchall()
    finally:
        conn.close()


def listar_livros_local():
    _ensure_versiculos_schema()
    conn = _connect_db()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT DISTINCT livro FROM versiculos ORDER BY "
            "CASE WHEN livro LIKE '1 %' THEN 1 "
            "WHEN livro LIKE '2 %' THEN 2 "
            "WHEN livro LIKE '3 %' THEN 3 ELSE 0 END, livro"
        )
        return [row[0] for row in cur.fetchall()]
    finally:
        conn.close()


def buscar_versiculo_aleatorio_local():
    _ensure_versiculos_schema()
    conn = _connect_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) FROM versiculos")
        total = cur.fetchone()[0]
        if not total:
            return None

        placeholder = "%s" if _db_url() else "?"
        deslocamento = random.SystemRandom().randrange(total)
        cur.execute(
            "SELECT livro, capitulo, versiculo, texto FROM versiculos "
            f"LIMIT 1 OFFSET {placeholder}",
            (deslocamento,),
        )
        row = cur.fetchone()
        return tuple(row) if row else None
    finally:
        conn.close()


def _ensure_schema():
    conn = _connect_db()
    try:
        if _db_url():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS respostas_biblicas (
                        id SERIAL PRIMARY KEY,
                        pergunta TEXT NOT NULL,
                        resposta TEXT NOT NULL,
                        categoria TEXT DEFAULT 'biblia',
                        fonte TEXT DEFAULT 'chatbot',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )
                conn.commit()
        else:
            cur = conn.cursor()
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS respostas_biblicas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    pergunta TEXT NOT NULL,
                    resposta TEXT NOT NULL,
                    categoria TEXT DEFAULT 'biblia',
                    fonte TEXT DEFAULT 'chatbot',
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.commit()
    finally:
        conn.close()


def _carregar_db():
    if _db_url():
        conn = _connect_db()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT pergunta, resposta, categoria, fonte FROM respostas_biblicas ORDER BY id ASC"
                )
                return [
                    {
                        "pergunta": row[0],
                        "resposta": row[1],
                        "categoria": row[2],
                        "fonte": row[3],
                    }
                    for row in cur.fetchall()
                ]
        finally:
            conn.close()

    conn = _connect_sqlite()
    try:
        cur = conn.cursor()
        cur.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='respostas_biblicas'"
        )
        if cur.fetchone():
            cur.execute(
                "SELECT pergunta, resposta, categoria, fonte FROM respostas_biblicas ORDER BY id ASC"
            )
            return [
                {
                    "pergunta": row[0],
                    "resposta": row[1],
                    "categoria": row[2],
                    "fonte": row[3],
                }
                for row in cur.fetchall()
            ]
    finally:
        conn.close()

    if not JSON_DB_PATH.exists():
        return []

    try:
        with JSON_DB_PATH.open("r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
            return dados if isinstance(dados, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def _salvar_db(registros):
    if _db_url():
        conn = _connect_db()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM respostas_biblicas")
                for item in registros:
                    cur.execute(
                        "INSERT INTO respostas_biblicas (pergunta, resposta, categoria, fonte) VALUES (%s, %s, %s, %s)",
                        (item.get("pergunta", ""), item.get("resposta", ""), item.get("categoria", "biblia"), item.get("fonte", "chatbot")),
                    )
            conn.commit()
        finally:
            conn.close()
        return

    conn = _connect_sqlite()
    try:
        cur = conn.cursor()
        cur.execute(
            "CREATE TABLE IF NOT EXISTS respostas_biblicas ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "pergunta TEXT NOT NULL, "
            "resposta TEXT NOT NULL, "
            "categoria TEXT DEFAULT 'biblia', "
            "fonte TEXT DEFAULT 'chatbot', "
            "created_at TEXT DEFAULT CURRENT_TIMESTAMP"
            ")"
        )
        cur.execute("DELETE FROM respostas_biblicas")
        for item in registros:
            cur.execute(
                "INSERT INTO respostas_biblicas (pergunta, resposta, categoria, fonte) VALUES (?, ?, ?, ?)",
                (item.get("pergunta", ""), item.get("resposta", ""), item.get("categoria", "biblia"), item.get("fonte", "chatbot")),
            )
        conn.commit()
    finally:
        conn.close()

    JSON_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with JSON_DB_PATH.open("w", encoding="utf-8") as arquivo:
        json.dump(registros, arquivo, ensure_ascii=False, indent=2)


def registrar_resposta(pergunta, resposta, categoria="biblia", fonte="chatbot"):
    _ensure_schema()
    item = {
        "pergunta": pergunta.strip(),
        "resposta": resposta.strip(),
        "categoria": categoria,
        "fonte": fonte,
    }

    if not item["pergunta"] or not item["resposta"]:
        return False

    if _db_url():
        conn = _connect_db()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT 1 FROM respostas_biblicas WHERE pergunta = %s AND resposta = %s LIMIT 1",
                    (item["pergunta"], item["resposta"]),
                )
                if cur.fetchone():
                    return True
                cur.execute(
                    "INSERT INTO respostas_biblicas (pergunta, resposta, categoria, fonte) VALUES (%s, %s, %s, %s)",
                    (item["pergunta"], item["resposta"], item["categoria"], item["fonte"]),
                )
            conn.commit()
            return True
        finally:
            conn.close()

    registros = _carregar_db()
    if any(r.get("pergunta", "").strip() == item["pergunta"] and r.get("resposta", "").strip() == item["resposta"] for r in registros):
        return True

    registros.append(item)
    _salvar_db(registros)
    return True


def listar_respostas(limit=50):
    registros = _carregar_db()
    return registros[-limit:] if limit else registros


def limpar_respostas():
    if _db_url():
        conn = _connect_db()
        try:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM respostas_biblicas")
            conn.commit()
        finally:
            conn.close()
        return True

    _salvar_db([])
    return True
