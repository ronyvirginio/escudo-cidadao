from flask import Flask, render_template, request, send_file, Response, abort, send_from_directory
import whois
from datetime import datetime
from urllib.parse import urlparse
import os
from flask_sqlalchemy import SQLAlchemy
import hmac
import markdown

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

CONTEUDO_DIR = os.path.join(app.root_path, 'conteudo')

def ler_artigo_md(slug):
    if not os.path.isdir(CONTEUDO_DIR):
        return None

    arquivos_validos = {
        f[:-3]: f for f in os.listdir(CONTEUDO_DIR) if f.endswith('.md')
    }
    if slug not in arquivos_validos:
        return None

    caminho = os.path.join(CONTEUDO_DIR, arquivos_validos[slug])
    with open(caminho, 'r', encoding='utf-8') as f:
        texto_bruto = f.read()

    conversor = markdown.Markdown(extensions=['meta', 'extra'])
    html_gerado = conversor.convert(texto_bruto)
    meta = conversor.Meta

    return {
        'slug': slug,
        'title': meta.get('title', [slug.replace('-', ' ').title()])[0],
        'description': meta.get('description', ['Estudo técnico sobre segurança digital e prevenção a golpes.'])[0],
        'category': meta.get('category', ['Radar de Golpes'])[0],
        'date': meta.get('date', ['2026-12-27'])[0],
        'read_time': meta.get('readtime', ['3 min'])[0],
        'html': html_gerado,
    }
def listar_artigos():
    if not os.path.isdir(CONTEUDO_DIR):
        return []

    artigos = []
    for arquivo in os.listdir(CONTEUDO_DIR):
        if arquivo.endswith('.md'):
            artigo = ler_artigo_md(arquivo[:-3])
            if artigo:
                artigos.append(artigo)

    artigos.sort(key=lambda item: item['date'], reverse=True)
    return artigos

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
    return render_template('simulador_ligacoes.html')


@app.route('/simuladores/whatsapp')
def simulador_whatsapp():
    return render_template('simulador_whatsapp.html')


@app.route('/ferramentas/whois')
def ferramenta_whois():
    return render_template('whois.html')


@app.route('/fui-vitima')
def fui_vitima():
    return render_template('fui_vitima.html')

@app.route('/radar')
def radar():
    artigos = listar_artigos()
    return render_template('radar.html', artigos=artigos)


@app.route('/radar/<slug>')
def ver_artigo(slug):
    artigo = ler_artigo_md(slug)
    if not artigo:
        abort(404)
    return render_template('artigo.html', artigo=artigo)


@app.route('/sitemap.xml')
def sitemap():
    base_url = 'https://escudocidadao.com.br'
    rotas_fixas = [
        ('/', '1.0', 'weekly'),
        ('/simuladores/ligacoes', '0.9', 'monthly'),
        ('/simuladores/whatsapp', '0.9', 'monthly'),
        ('/ferramentas/whois', '0.9', 'monthly'),
        ('/fui-vitima', '0.9', 'monthly'),
        ('/radar', '0.9', 'weekly'),
        ('/sobre', '0.8', 'monthly'),
    ]

    urls_xml = []
    for caminho, prioridade, freq in rotas_fixas:
        urls_xml.append(
            f"  <url>\n"
            f"    <loc>{base_url}{caminho}</loc>\n"
            f"    <changefreq>{freq}</changefreq>\n"
            f"    <priority>{prioridade}</priority>\n"
            f"  </url>"
        )

    for artigo in listar_artigos():
        urls_xml.append(
            f"  <url>\n"
            f"    <loc>{base_url}/radar/{artigo['slug']}</loc>\n"
            f"    <lastmod>{artigo['date']}</lastmod>\n"
            f"    <changefreq>monthly</changefreq>\n"
            f"    <priority>0.8</priority>\n"
            f"  </url>"
        )

    xml_final = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + '\n'.join(urls_xml)
        + '\n</urlset>'
    )
    return Response(xml_final, mimetype='application/xml')



@app.route('/sobre')
def sobre():
    return render_template('sobre.html')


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

    return render_template('whois.html', alerta=alerta, classe_alerta=classe_alerta, url_testada=url_testada,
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