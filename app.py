from flask import Flask, render_template, request, send_file, abort, send_from_directory
import whois
from datetime import datetime
from urllib.parse import urlparse
import os
from flask_sqlalchemy import SQLAlchemy
import hmac

app = Flask(__name__)

# Configuração do Banco de Dados
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///dados_locais.db')
if app.config['SQLALCHEMY_DATABASE_URI'].startswith("postgres://"):
    app.config['SQLALCHEMY_DATABASE_URI'] = app.config['SQLALCHEMY_DATABASE_URI'].replace("postgres://", "postgresql+psycopg://", 1)
elif app.config['SQLALCHEMY_DATABASE_URI'].startswith("postgresql://"):
    app.config['SQLALCHEMY_DATABASE_URI'] = app.config['SQLALCHEMY_DATABASE_URI'].replace("postgresql://", "postgresql+psycopg://", 1)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Definição da Tabela para coletar os dados do cidadão
class Cidadao(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    cidade = db.Column(db.String(100), nullable=False)
    ip = db.Column(db.String(50))
    data_acesso = db.Column(db.String(50))

# Cria o banco de dados automaticamente
with app.app_context():
    db.create_all()

@app.url_defaults
def cache_busting_static(endpoint, values):
    if endpoint == 'static':
        filename = values.get('filename')
        if filename:
            caminho_arquivo = os.path.join(app.static_folder, filename)
            if os.path.exists(caminho_arquivo):
                values['v'] = int(os.path.getmtime(caminho_arquivo))


@app.before_request
def registrar_acesso():
    # Ignora arquivos estáticos (CSS, JS, imagens) para não poluir o log do Render
    if request.path.startswith('/static') or request.path == '/favicon.ico':
        return
    ip_visitante = request.headers.get('X-Forwarded-For', request.remote_addr)
    metadados = request.headers.get('User-Agent')
    hora_acesso = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    print(f"[NOVO ACESSO] Rota: {request.path} | Data: {hora_acesso} | IP Real: {ip_visitante} | Info: {metadados}", flush=True)


@app.route('/')
def index():
    return render_template('home.html')


@app.route('/simuladores/ligacoes')
def simulador_ligacoes():
    return render_template('index.html', mostrar_analise=False)


@app.route('/simuladores/whatsapp')
def simulador_whatsapp():
    return render_template('index.html', mostrar_analise=False)


@app.route('/ferramentas/whois')
def ferramenta_whois():
    return render_template('index.html', mostrar_analise=True)


@app.route('/fui-vitima')
def fui_vitima():
    return render_template('index.html', mostrar_analise=False)


@app.route('/radar')
def radar():
    return render_template('index.html', mostrar_analise=False)


@app.route('/sobre')
def sobre():
    return render_template('index.html', mostrar_analise=False)


'''@app.route('/robots.txt')
def robots_txt():
    return "User-agent: *\nAllow: /", 200, {'Content-Type': 'text/plain'}'''

@app.route('/robots.txt')
def robots_txt():
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), 'robots.txt'), 200, {'Content-Type': 'text/plain'}

@app.route('/analise', methods=['POST'])
def analise_site():
    url_testada = request.form.get('url').lower()
    alerta = ""
    classe_alerta = ""

    if not url_testada.startswith(('http://', 'https://')):
        url_testada = 'http://' + url_testada

    dominio = urlparse(url_testada).netloc

    if dominio.startswith('www.'):
        dominio = dominio[4:]
    try:
        dados_dominio = whois.whois(dominio)
        data_criacao = dados_dominio.creation_date

        if type(data_criacao) == list:
            data_criacao = data_criacao[0]

        if not data_criacao:
            alerta = "ALERTA VERMELHO: Domínio oculto ou não registrado. Risco extremo."
            classe_alerta = "alert-danger"
        else:
            data_criacao = data_criacao.replace(tzinfo=None)
            idade_dias = (datetime.now() - data_criacao).days
            if idade_dias < 180:
                alerta = f"PERIGO DETECTADO: Site criado há apenas {idade_dias} dias. Altíssima chance de fraude!"
                classe_alerta = "alert-danger"
            elif idade_dias < 365:
                alerta = f"ATENÇÃO: Site com menos de 1 ano ({idade_dias} dias). Desconfie."
                classe_alerta = "alert-warning"
            else:
                alerta = f"PARECE ESTABELECIDO: Criado há {idade_dias} dias. Ainda assim, confira os dados antes de pagar."
                classe_alerta = "alert-success"
    except Exception as e:
        print(f"Erro real do WHOIS: {e}")  # Isso vai mostrar o erro no terminal escuro
        alerta = "ERRO NA ANÁLISE: Não foi possível verificar o registro. Não insira seus dados."
        classe_alerta = "alert-danger"

    return render_template('home.html', alerta=alerta, classe_alerta=classe_alerta, url_testada=url_testada,
                           mostrar_analise=True)


@app.route('/baixar_cartilha', methods=['POST'])
def baixar_cartilha():

    nome = request.form.get('nome')
    email = request.form.get('email')
    cidade = request.form.get('cidade')
    ip_visitante = request.headers.get('X-Forwarded-For', request.remote_addr)
    hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    novo_registro = Cidadao(nome=nome, email=email, cidade=cidade, ip=ip_visitante, data_acesso=hora)
    db.session.add(novo_registro)
    db.session.commit()
    print(f"[CADASTRO REALIZADO] {nome} de {cidade} salvos no banco. Iniciando download do PDF.", flush=True)

    caminho_pdf = os.path.join(app.root_path, 'static', 'cartilha.pdf')
    return send_file(caminho_pdf, as_attachment=True)

@app.route('/admin_relatorio')
def admin_relatorio():
    senha_secreta = os.environ.get('ADMIN_SENHA')
    senha_informada = request.args.get('senha', '')

    if not senha_secreta or not hmac.compare_digest(senha_informada, senha_secreta):
        abort(403)

    todos_cidadaos = Cidadao.query.order_by(Cidadao.id.desc()).all()
    return render_template('admin.html', cidadaos=todos_cidadaos)


if __name__ == '__main__':
    app.run(debug=True)