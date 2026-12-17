from datetime import datetime

from flask import Flask, jsonify, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Mantido igual ao projeto original: o banco SQLite continua sendo rastro.db
# na pasta instance/ do Flask. Não apague nem substitua seu banco existente.
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///rastro.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


# ---------------------------------------------------------------------------
# MODELOS DO BANCO DE DADOS
# Os nomes das tabelas e colunas foram preservados para compatibilidade.
# ---------------------------------------------------------------------------
class Notebook(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    codigo = db.Column(db.String(20), unique=True, nullable=False)
    fabricante = db.Column(db.String(100))
    modelo = db.Column(db.String(100))
    serial_bios = db.Column(db.String(100), unique=True)
    processador = db.Column(db.String(150))
    ram_gb = db.Column(db.Integer)
    armazenamento = db.Column(db.String(150))
    observacoes = db.Column(db.Text, default="")
    status = db.Column(db.String(30), default="Disponível")
    data_cadastro = db.Column(db.DateTime, default=datetime.now)
    movimentacoes = db.relationship(
        "Historico",
        backref="notebook",
        lazy=True,
        order_by="Historico.id.desc()",
        cascade="all, delete-orphan",
    )


class Historico(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    notebook_id = db.Column(
        db.Integer, db.ForeignKey("notebook.id"), nullable=False
    )
    acao = db.Column(db.String(50), nullable=False)
    quem_entregou = db.Column(db.String(100))
    quem_recebeu = db.Column(db.String(100))
    observacao = db.Column(db.String(200))
    data_evento = db.Column(db.DateTime, default=datetime.now)


with app.app_context():
    db.create_all()


# ---------------------------------------------------------------------------
# API DO COLETOR VIA PENDRIVE
# Endpoint, método, campos recebidos e formato das respostas preservados.
# ---------------------------------------------------------------------------
@app.route("/api/notebooks", methods=["POST"])
def cadastrar_via_pendrive():
    dados = request.get_json()
    serial = dados.get("serial_fabricante")

    existente = Notebook.query.filter_by(serial_bios=serial).first()
    if existente:
        return (
            jsonify({
                "mensagem": "Notebook já cadastrado anteriormente!",
                "codigo_etiqueta": existente.codigo,
            }),
            200,
        )

    ultimo = Notebook.query.order_by(Notebook.id.desc()).first()
    proximo_num = (ultimo.id + 1) if ultimo else 1
    novo_codigo = f"A-{proximo_num:03d}"

    novo_nb = Notebook(
        codigo=novo_codigo,
        fabricante=dados.get("fabricante"),
        modelo=dados.get("modelo"),
        serial_bios=serial,
        processador=dados.get("processador"),
        ram_gb=dados.get("ram_gb"),
        armazenamento=dados.get("armazenamento"),
    )
    db.session.add(novo_nb)
    db.session.commit()

    return (
        jsonify({
            "mensagem": "Cadastrado com sucesso!",
            "codigo_etiqueta": novo_codigo,
        }),
        201,
    )


# ---------------------------------------------------------------------------
# TELAS DO SISTEMA
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    busca = request.args.get("busca", "").strip()

    if busca:
        notebooks = (
            Notebook.query.filter(
                (Notebook.codigo.ilike(f"%{busca}%"))
                | (Notebook.modelo.ilike(f"%{busca}%"))
                | (Notebook.serial_bios.ilike(f"%{busca}%"))
                | (Notebook.observacoes.ilike(f"%{busca}%"))
            )
            .order_by(Notebook.id.desc())
            .all()
        )
    else:
        notebooks = Notebook.query.order_by(Notebook.id.desc()).all()

    return render_template(
        "index.html",
        notebooks=notebooks,
        busca=busca,
    )


@app.route("/notebook/<int:id>")
def detalhes(id):
    nb = Notebook.query.get_or_404(id)
    return render_template("detalhes.html", nb=nb)


@app.route("/observacao/<int:id>", methods=["POST"])
def salvar_observacao(id):
    nb = Notebook.query.get_or_404(id)
    nb.observacoes = request.form.get("observacoes", "").strip()
    db.session.commit()
    return redirect(url_for("detalhes", id=nb.id))


@app.route("/movimentar/<int:id>", methods=["POST"])
def movimentar(id):
    nb = Notebook.query.get_or_404(id)
    acao = request.form.get("acao")
    quem_entregou = request.form.get("quem_entregou", "").strip()
    quem_recebeu = request.form.get("quem_recebeu", "").strip()
    observacao = request.form.get("observacao", "").strip()

    if acao == "Emprestado":
        nb.status = "Emprestado"
    elif acao in ("Devolvido", "Retornou do Bazar"):
        nb.status = "Disponível"
    elif acao == "Enviado ao Bazar":
        nb.status = "Enviado ao Bazar"

    registro = Historico(
        notebook_id=nb.id,
        acao=acao,
        quem_entregou=quem_entregou,
        quem_recebeu=quem_recebeu,
        observacao=observacao,
    )
    db.session.add(registro)
    db.session.commit()
    return redirect(url_for("detalhes", id=nb.id))


@app.route("/excluir/<int:id>", methods=["POST"])
def excluir(id):
    nb = Notebook.query.get_or_404(id)
    db.session.delete(nb)
    db.session.commit()
    return redirect(url_for("index"))


if __name__ == "__main__":
    # Acessível na rede local, como no projeto original.
    # debug=False evita o depurador em uso normal.
    app.run(host="0.0.0.0", port=5000, debug=False)
