from Flask import Flask, request, redirect, render_template, jsonify
import sqlite3

app = Flask(__name__)

# ==========================================================
# BANCO DE DADOS
# ==========================================================

DATABASE = "banco.db"


def conectar_banco():
    conexao = sqlite3.connect(DATABASE)
    conexao.row_factory = sqlite3.Row
    return conexao


def criar_banco():

    conexao = conectar_banco()
    cursor = conexao.cursor()

    # ======================================================
    # ALUNOS
    # ======================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alunos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            portugues REAL NOT NULL DEFAULT 0,
            matematica REAL NOT NULL DEFAULT 0,
            ciencias REAL NOT NULL DEFAULT 0,
            historia REAL NOT NULL DEFAULT 0,
            geografia REAL NOT NULL DEFAULT 0,
            educacao_fisica REAL NOT NULL DEFAULT 0,
            media REAL NOT NULL DEFAULT 0
        )
    """)

    # Verifica se o banco antigo precisa das novas colunas
    cursor.execute("PRAGMA table_info(alunos)")
    colunas = [coluna["name"] for coluna in cursor.fetchall()]

    if "geografia" not in colunas:
        cursor.execute("""
            ALTER TABLE alunos
            ADD COLUMN geografia REAL NOT NULL DEFAULT 0
        """)

    if "educacao_fisica" not in colunas:
        cursor.execute("""
            ALTER TABLE alunos
            ADD COLUMN educacao_fisica REAL NOT NULL DEFAULT 0
        """)

    # ======================================================
    # APROVADOS
    # ======================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS aprovados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            turma TEXT NOT NULL,
            media REAL NOT NULL
        )
    """)

    # ======================================================
    # ANOTAÇÕES
    # ======================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS anotacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            disciplina TEXT NOT NULL,
            data TEXT NOT NULL,
            anotacao TEXT NOT NULL
        )
    """)

    # ======================================================
    # PLANOS
    # ======================================================

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS planos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            professor TEXT NOT NULL,
            turma TEXT NOT NULL,
            periodo TEXT NOT NULL,
            objetivos TEXT,
            conteudos TEXT,
            metodologia TEXT,
            atividades TEXT,
            avaliacao TEXT,
            recursos TEXT,
            observacoes TEXT
        )
    """)

    conexao.commit()
    conexao.close()


criar_banco()


# ==========================================================
# ROTA PRINCIPAL
# ==========================================================

@app.route("/")
def index():
    return render_template("index.html")


# ==========================================================
# PAINEL
# ==========================================================

@app.route("/painel")
def painel():
    return render_template("painel.html")


# ==========================================================
# ROTAS DAS MATÉRIAS
# ==========================================================

@app.route("/portugues")
def portugues():
    return render_template("portugues.html")


@app.route("/matematica")
def matematica():
    return render_template("matematica.html")


@app.route("/ciencias")
def ciencias():
    return render_template("ciencias.html")


@app.route("/historia")
def historia():
    return render_template("historia.html")


@app.route("/geografia")
def geografia():
    return render_template("geografia.html")


@app.route("/educacaofisica")
def educacao_fisica():
    return render_template("educacaofisica.html")


# ==========================================================
# CADASTRO
# ==========================================================

@app.route("/cadastro")
def cadastro():
    return render_template("cadastro.html")


# ==========================================================
# SALVAR ALUNO
# ==========================================================

@app.route("/salvar_aluno", methods=["POST"])
def salvar_aluno():

    nome = request.form.get("nome", "").strip()

    if not nome:
        return "Nome do aluno é obrigatório.", 400

    try:
        portugues = float(request.form.get("portugues", 0) or 0)
        matematica = float(request.form.get("matematica", 0) or 0)
        ciencias = float(request.form.get("ciencias", 0) or 0)
        historia = float(request.form.get("historia", 0) or 0)
        geografia = float(request.form.get("geografia", 0) or 0)
        educacao_fisica = float(
            request.form.get("educacao_fisica", 0) or 0
        )

    except ValueError:
        return "Digite apenas números válidos.", 400

    # Média das 6 matérias
    media = (
        portugues +
        matematica +
        ciencias +
        historia +
        geografia +
        educacao_fisica
    ) / 6

    conexao = conectar_banco()

    conexao.execute("""
        INSERT INTO alunos (
            nome,
            portugues,
            matematica,
            ciencias,
            historia,
            geografia,
            educacao_fisica,
            media
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        nome,
        portugues,
        matematica,
        ciencias,
        historia,
        geografia,
        educacao_fisica,
        media
    ))

    conexao.commit()
    conexao.close()

    return redirect("/medias")


# ==========================================================
# MÉDIAS
# ==========================================================

@app.route("/medias")
def medias():

    conexao = conectar_banco()

    alunos = conexao.execute("""
        SELECT *
        FROM alunos
        ORDER BY nome
    """).fetchall()

    conexao.close()

    return render_template(
        "medias.html",
        alunos=alunos
    )


# ==========================================================
# EXCLUIR ALUNO
# ==========================================================

@app.route("/excluir_aluno/<int:id>", methods=["POST"])
def excluir_aluno(id):

    conexao = conectar_banco()

    conexao.execute(
        "DELETE FROM alunos WHERE id = ?",
        (id,)
    )

    conexao.commit()
    conexao.close()

    return redirect("/medias")


# ==========================================================
# APROVADOS
# ==========================================================

@app.route("/aprovados")
def aprovados():

    conexao = conectar_banco()

    alunos = conexao.execute("""
        SELECT *
        FROM aprovados
        ORDER BY nome
    """).fetchall()

    conexao.close()

    return render_template(
        "aprovados.html",
        alunos=alunos
    )


# ==========================================================
# SALVAR APROVADO
# ==========================================================

@app.route("/salvar_aprovado", methods=["POST"])
def salvar_aprovado():

    nome = request.form.get("nome", "").strip()
    turma = request.form.get("turma", "").strip()

    try:
        media = float(request.form.get("media", 0) or 0)
    except ValueError:
        return "Média inválida.", 400

    if not nome or not turma:
        return "Preencha nome e turma.", 400

    conexao = conectar_banco()

    conexao.execute("""
        INSERT INTO aprovados
        (nome, turma, media)
        VALUES (?, ?, ?)
    """, (
        nome,
        turma,
        media
    ))

    conexao.commit()
    conexao.close()

    return redirect("/aprovados")


# ==========================================================
# EXCLUIR APROVADO
# ==========================================================

@app.route("/excluir_aprovado/<int:id>", methods=["POST"])
def excluir_aprovado(id):

    conexao = conectar_banco()

    conexao.execute(
        "DELETE FROM aprovados WHERE id = ?",
        (id,)
    )

    conexao.commit()
    conexao.close()

    return redirect("/aprovados")


# ==========================================================
# ANOTAÇÕES
# ==========================================================

@app.route("/anotacoes")
def anotacoes():

    conexao = conectar_banco()

    anotacoes = conexao.execute("""
        SELECT *
        FROM anotacoes
        ORDER BY id DESC
    """).fetchall()

    conexao.close()

    return render_template(
        "anotacoes.html",
        anotacoes=anotacoes
    )


# ==========================================================
# SALVAR ANOTAÇÃO
# ==========================================================

@app.route("/salvar_anotacao", methods=["POST"])
def salvar_anotacao():

    disciplina = request.form.get("disciplina", "").strip()
    data = request.form.get("data", "").strip()
    anotacao = request.form.get("anotacao", "").strip()

    if not disciplina or not data or not anotacao:
        return "Preencha todos os campos.", 400

    conexao = conectar_banco()

    conexao.execute("""
        INSERT INTO anotacoes
        (disciplina, data, anotacao)
        VALUES (?, ?, ?)
    """, (
        disciplina,
        data,
        anotacao
    ))

    conexao.commit()
    conexao.close()

    return redirect("/anotacoes")


# ==========================================================
# EXCLUIR ANOTAÇÃO
# ==========================================================

@app.route("/excluir_anotacao/<int:id>", methods=["POST"])
def excluir_anotacao(id):

    conexao = conectar_banco()

    conexao.execute(
        "DELETE FROM anotacoes WHERE id = ?",
        (id,)
    )

    conexao.commit()
    conexao.close()

    return redirect("/anotacoes")


# ==========================================================
# PLANOS DE ENSINO
# ==========================================================

@app.route("/planos")
def planos():

    conexao = conectar_banco()

    planos = conexao.execute("""
        SELECT *
        FROM planos
        ORDER BY id DESC
    """).fetchall()

    conexao.close()

    return render_template(
        "planos.html",
        planos=planos
    )


# ==========================================================
# SALVAR PLANO
# ==========================================================

@app.route("/salvar_plano", methods=["POST"])
def salvar_plano():

    professor = request.form.get("professor", "").strip()
    turma = request.form.get("turma", "").strip()
    periodo = request.form.get("periodo", "").strip()
    objetivos = request.form.get("objetivos", "").strip()
    conteudos = request.form.get("conteudos", "").strip()
    metodologia = request.form.get("metodologia", "").strip()
    atividades = request.form.get("atividades", "").strip()
    avaliacao = request.form.get("avaliacao", "").strip()
    recursos = request.form.get("recursos", "").strip()
    observacoes = request.form.get("observacoes", "").strip()

    if not professor or not turma or not periodo:
        return "Professor, turma e período são obrigatórios.", 400

    conexao = conectar_banco()

    conexao.execute("""
        INSERT INTO planos (
            professor,
            turma,
            periodo,
            objetivos,
            conteudos,
            metodologia,
            atividades,
            avaliacao,
            recursos,
            observacoes
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        professor,
        turma,
        periodo,
        objetivos,
        conteudos,
        metodologia,
        atividades,
        avaliacao,
        recursos,
        observacoes
    ))

    conexao.commit()
    conexao.close()

    return redirect("/planos")


# ==========================================================
# EXCLUIR PLANO
# ==========================================================

@app.route("/excluir_plano/<int:id>", methods=["POST"])
def excluir_plano(id):

    conexao = conectar_banco()

    conexao.execute(
        "DELETE FROM planos WHERE id = ?",
        (id,)
    )

    conexao.commit()
    conexao.close()

    return redirect("/planos")


# ==========================================================
# API DOS ALUNOS
# ==========================================================

@app.route("/api/alunos")
def api_alunos():

    conexao = conectar_banco()

    alunos = conexao.execute("""
        SELECT
            id,
            nome,
            portugues,
            matematica,
            ciencias,
            historia,
            geografia,
            educacao_fisica,
            media
        FROM alunos
        ORDER BY nome
    """).fetchall()

    conexao.close()

    resultado = []

    for aluno in alunos:
        resultado.append({
            "id": aluno["id"],
            "nome": aluno["nome"],
            "portugues": aluno["portugues"],
            "matematica": aluno["matematica"],
            "ciencias": aluno["ciencias"],
            "historia": aluno["historia"],
            "geografia": aluno["geografia"],
            "educacao_fisica": aluno["educacao_fisica"],
            "media": aluno["media"]
        })

    return jsonify(resultado)


# ==========================================================
# INICIAR SERVIDOR
# ==========================================================

if __name__ == "__main__":
    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )
