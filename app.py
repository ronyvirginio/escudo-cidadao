from flask import Flask, render_template, request, send_file, Response, abort, send_from_directory
import whois
from datetime import datetime
from urllib.parse import urlparse
import os
from flask_sqlalchemy import SQLAlchemy
import hmac
import markdown
import re
import ipaddress
import requests
import time
import math
import unicodedata
import json
import urllib.request
import urllib.error
from collections import OrderedDict
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from werkzeug.middleware.proxy_fix import ProxyFix

app = Flask(__name__)

app.wsgi_app = ProxyFix(app.wsgi_app, x_for=3, x_proto=1, x_host=1, x_prefix=1)
limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=["200 per day", "60 per hour"],
    storage_uri="memory://",
)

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

_cache_radar = {'assinatura': None, 'artigos': []}

def normalizar_texto(texto):
    """Remove acentos e converte para minúsculas para buscas precisas."""
    texto_nfkd = unicodedata.normalize('NFKD', texto or '')
    sem_acentos = ''.join(c for c in texto_nfkd if not unicodedata.combining(c))
    return sem_acentos.lower()


def ler_artigo_md(slug):
    """Lê e converte um arquivo .md específico da pasta conteudo/ com segurança."""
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

    title = meta.get('title', [slug.replace('-', ' ').title()])[0]
    description = meta.get('description', ['Estudo técnico sobre segurança digital e prevenção a golpes.'])[0]
    category = meta.get('category', ['Radar de Golpes'])[0]
    date = meta.get('date', ['2026-12-27'])[0]
    read_time = meta.get('readtime', ['3 min'])[0]

    texto_limpo = re.sub(r'<[^>]+>', ' ', html_gerado)

    return {
        'slug': slug,
        'title': title,
        'description': description,
        'category': category,
        'date': date,
        'read_time': read_time,
        'html': html_gerado,
        'busca_titulo': normalizar_texto(f"{title} {description} {category}"),
        'busca_completa': normalizar_texto(f"{title} {description} {category} {texto_limpo}"),
    }


def listar_artigos():
    """Retorna todos os artigos da pasta conteudo/ com cache automático por modificação."""
    if not os.path.isdir(CONTEUDO_DIR):
        return []

    arquivos_md = sorted(f for f in os.listdir(CONTEUDO_DIR) if f.endswith('.md'))
    assinatura = tuple(
        (f, os.path.getmtime(os.path.join(CONTEUDO_DIR, f)))
        for f in arquivos_md
    )

    if _cache_radar['assinatura'] == assinatura:
        return _cache_radar['artigos']

    artigos = []
    for arquivo in arquivos_md:
        artigo = ler_artigo_md(arquivo[:-3])
        if artigo:
            artigos.append(artigo)

    artigos.sort(key=lambda item: item['date'], reverse=True)
    _cache_radar['assinatura'] = assinatura
    _cache_radar['artigos'] = artigos
    return artigos


# MANTENHA ESTA PARTE INTACTA ABAIXO:
class CacheMemoria:
    def __init__(self, max_itens=200, ttl_segundos=21600):
        self.max_itens = max_itens
        self.ttl = ttl_segundos
        self._dados = OrderedDict()

    def get(self, chave):
        item = self._dados.get(chave)
        if not item:
            return None
        valor, expira_em = item
        if time.time() > expira_em:
            self._dados.pop(chave, None)
            return None
        self._dados.move_to_end(chave)
        return valor

    def set(self, chave, valor):
        if chave in self._dados:
            self._dados.move_to_end(chave)
        self._dados[chave] = (valor, time.time() + self.ttl)
        if len(self._dados) > self.max_itens:
            self._dados.popitem(last=False)


cache_cnpj = CacheMemoria(max_itens=200, ttl_segundos=86400)  # 24 horas
cache_ip = CacheMemoria(max_itens=300, ttl_segundos=21600)    # 6 horas
cache_whois = CacheMemoria(max_itens=300, ttl_segundos=86400)  # 24 horas



def normalizar_dominio(url_bruta):
    texto = (url_bruta or '').strip().lower()
    if not texto.startswith(('http://', 'https://')):
        texto = 'http://' + texto
    dominio = urlparse(texto).hostname or ''
    if dominio.startswith('www.'):
        dominio = dominio[4:]
    return dominio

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
    print(
        f"[NOVO ACESSO] Rota: {request.path} | Data: {hora_acesso} | "
        f"remote_addr: {request.remote_addr} | XFF: {request.headers.get('X-Forwarded-For')} | Info: {metadados}",
        flush=True
    )


@app.route('/')
def index():
    ultimos_artigos = listar_artigos()[:3]
    return render_template('home.html', ultimos_artigos=ultimos_artigos)

@app.route('/simuladores/ligacoes')
def simulador_ligacoes():
    return render_template('simulador_ligacoes.html')


@app.route('/simuladores/whatsapp')
def simulador_whatsapp():
    return render_template('simulador_whatsapp.html')


@app.route('/ferramentas/whois')
@limiter.limit("10 per minute")
def ferramenta_whois():
    return render_template('whois.html')

@app.route('/ferramentas/cnpj', methods=['GET', 'POST'])
@limiter.limit("10 per minute", methods=["POST"])
def ferramenta_cnpj():
    dados = None
    alerta = None
    classe_alerta = None
    cnpj_digitado = ''

    if request.method == 'POST':
        cnpj_digitado = request.form.get('cnpj', '').strip()
        cnpj_limpo = re.sub(r'\D', '', cnpj_digitado)

        if len(cnpj_limpo) != 14:
            alerta = "CNPJ inválido. Digite exatamente os 14 números (com ou sem pontuação)."
            classe_alerta = "alert-warning"
        else:
            em_cache = cache_cnpj.get(cnpj_limpo)
            if em_cache:
                dados, alerta, classe_alerta = em_cache
                print(f"[CACHE HIT] CNPJ: {cnpj_limpo}", flush=True)
            else:
                try:
                    resp = requests.get(
                        f"https://brasilapi.com.br/api/cnpj/v1/{cnpj_limpo}",
                        headers={'User-Agent': 'EscudoDigitalCidadao/1.0'},
                        timeout=6
                    )

                    if resp.status_code == 200:
                        bruto = resp.json()
                        situacao = bruto.get('descricao_situacao_cadastral') or 'NÃO INFORMADA'
                        data_abertura = bruto.get('data_inicio_atividade') or ''
                        capital = bruto.get('capital_social') or 0

                        dias_abertura = None
                        data_formatada = 'Não informada'
                        if data_abertura:
                            try:
                                dt = datetime.strptime(data_abertura, '%Y-%m-%d')
                                dias_abertura = (datetime.now() - dt).days
                                data_formatada = dt.strftime('%d/%m/%Y')
                            except ValueError:
                                data_formatada = data_abertura

                    # Classificação de risco para o cidadão
                        if situacao.upper() != 'ATIVA':
                            alerta = f"🔴 ALERTA MÁXIMO: Este CNPJ consta como {situacao.upper()} na Receita Federal. Não realize pagamentos."
                            classe_alerta = "alert-danger"
                        elif dias_abertura is not None and dias_abertura < 180:
                            alerta = f"🟡 ATENÇÃO: Empresa aberta há apenas {dias_abertura} dias. Desconfie se o site disser ser 'tradicional' ou oferecer descontos irreais."
                            classe_alerta = "alert-warning"
                        else:
                            alerta = "🟢 CNPJ ATIVO na Receita Federal. Ainda assim, confira abaixo se a atividade principal (CNAE) bate com o que a loja está vendendo."
                            classe_alerta = "alert-success"

                        dados = {
                            'cnpj': f"{cnpj_limpo[:2]}.{cnpj_limpo[2:5]}.{cnpj_limpo[5:8]}/{cnpj_limpo[8:12]}-{cnpj_limpo[12:]}",
                            'razao_social': bruto.get('razao_social') or 'Não informada',
                            'nome_fantasia': bruto.get('nome_fantasia') or 'Não possui',
                            'situacao': situacao,
                            'data_abertura': data_formatada,
                            'dias_abertura': dias_abertura,
                            'cnae': bruto.get('cnae_fiscal_descricao') or 'Não informada',
                            'cidade_uf': f"{bruto.get('municipio', '')} - {bruto.get('uf', '')}".strip(' -'),
                            'capital': f"R$ {capital:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.'),
                        }
                        cache_cnpj.set(cnpj_limpo, (dados, alerta, classe_alerta))
                        print(f"[API CALL] CNPJ: {cnpj_limpo}", flush=True)
                    elif resp.status_code == 404:
                        alerta = "🔴 CNPJ não encontrado na base da Receita Federal. Pode ser um número inventado."
                        classe_alerta = "alert-danger"
                    else:
                        alerta = "⚠️ A base de consulta está temporariamente indisponível. Tente novamente em alguns instantes."
                        classe_alerta = "alert-warning"
                except requests.RequestException:
                    alerta = "⚠️ Tempo esgotado ao consultar a Receita Federal. Tente novamente."
                    classe_alerta = "alert-warning"

    return render_template(
        'cnpj.html',
        dados=dados,
        alerta=alerta,
        classe_alerta=classe_alerta,
        cnpj_digitado=cnpj_digitado
    )


@app.route('/ferramentas/ip', methods=['GET', 'POST'])
@limiter.limit("10 per minute", methods=["POST"])
def ferramenta_ip():
    dados = None
    alerta = None
    classe_alerta = None
    ip_digitado = ''

    if request.method == 'POST':
        if request.form.get('acao') == 'meu_ip':
            ip_bruto = request.headers.get('X-Forwarded-For', request.remote_addr) or ''
            ip_digitado = ip_bruto.split(',')[0].strip()
        else:
            ip_digitado = request.form.get('ip', '').strip()

        try:
            ip_obj = ipaddress.ip_address(ip_digitado)
            if not ip_obj.is_global:
                alerta = "🟡 Este é um IP privado ou local (rede interna/roteador) e não pode ser rastreado na internet pública."
                classe_alerta = "alert-warning"
            else:
                chave_ip = str(ip_obj)
                em_cache = cache_ip.get(chave_ip)

                if em_cache:
                    dados, alerta, classe_alerta = em_cache
                    print(f"[CACHE HIT] IP: {chave_ip}", flush=True)
                else:
                    resp = requests.get(
                        f"http://ip-api.com/json/{chave_ip}",
                        params={
                            'fields': 'status,message,country,regionName,city,isp,org,as,proxy,hosting,query',
                            'lang': 'pt-BR'
                        },
                        timeout=5
                    )
                    bruto = resp.json()
                    if resp.status_code != 200:
                        bruto = {}
                    else:
                        try:
                            bruto = resp.json()
                        except ValueError:
                            bruto = {}

                    if bruto.get('status') == 'success':
                        eh_proxy = bruto.get('proxy', False)
                        eh_hosting = bruto.get('hosting', False)

                        if eh_proxy:
                            alerta = "🔴 ATENÇÃO: Este IP está identificado como Proxy, VPN ou nó Tor — frequentemente usado para ocultar a localização real."
                            classe_alerta = "alert-danger"
                        elif eh_hosting:
                            alerta = "🟡 INFRAESTRUTURA DE SERVIDOR: Este IP pertence a um datacenter/provedor de nuvem (não é internet residencial)."
                            classe_alerta = "alert-warning"
                        else:
                            alerta = "🟢 IP público identificado. A localização abaixo indica a região do provedor de internet (não o endereço físico exato)."
                            classe_alerta = "alert-info"

                        dados = {
                            'ip': bruto.get('query'),
                            'pais': bruto.get('country') or 'Não informado',
                            'regiao': bruto.get('regionName') or 'Não informada',
                            'cidade': bruto.get('city') or 'Não informada',
                            'isp': bruto.get('isp') or 'Não informado',
                            'org': bruto.get('org') or 'Não informado',
                            'asn': bruto.get('as') or 'Não informado',
                            'proxy': eh_proxy,
                            'hosting': eh_hosting,
                        }

                        cache_ip.set(chave_ip, (dados, alerta, classe_alerta))
                        print(f"[API CALL] IP: {chave_ip}", flush=True)
                    else:
                        alerta = "⚠️ Não foi possível obter dados para este endereço IP."
                        classe_alerta = "alert-warning"
        except ValueError:
            alerta = "IP inválido. Informe um IPv4 (ex: 8.8.8.8) ou IPv6 válido."
            classe_alerta = "alert-warning"
        except requests.RequestException:
            alerta = "⚠️ Tempo esgotado ao consultar o serviço de geolocalização de IP. Tente novamente."
            classe_alerta = "alert-warning"

    return render_template(
        'ip.html',
        dados=dados,
        alerta=alerta,
        classe_alerta=classe_alerta,
        ip_digitado=ip_digitado
    )

@app.route('/fui-vitima')
def fui_vitima():
    return render_template('fui_vitima.html')

@app.route('/radar')
def radar():
    todos_artigos = listar_artigos()
    categorias = sorted({a['category'] for a in todos_artigos})

    termo_busca = request.args.get('q', '').strip()
    categoria_ativa = request.args.get('cat', '').strip()
    pagina = request.args.get('page', 1, type=int)

    artigos_filtrados = todos_artigos

    if categoria_ativa:
        artigos_filtrados = [
            a for a in artigos_filtrados if a['category'] == categoria_ativa
        ]

    if termo_busca:
        palavras = normalizar_texto(termo_busca).split()
        artigos_filtrados = [
            a for a in artigos_filtrados
            if all(p in a['busca_completa'] for p in palavras)
        ]
        artigos_filtrados.sort(
            key=lambda a: all(p in a['busca_titulo'] for p in palavras),
            reverse=True
        )

    por_pagina = 12
    total_resultados = len(artigos_filtrados)
    total_paginas = max(1, math.ceil(total_resultados / por_pagina))
    pagina = max(1, min(pagina, total_paginas))

    inicio = (pagina - 1) * por_pagina
    artigos_pagina = artigos_filtrados[inicio:inicio + por_pagina]

    return render_template(
        'radar.html',
        artigos=artigos_pagina,
        categorias=categorias,
        termo_busca=termo_busca,
        categoria_ativa=categoria_ativa,
        pagina=pagina,
        total_paginas=total_paginas,
        total_resultados=total_resultados,
        total_acervo=len(todos_artigos)
    )



@app.route('/radar/<slug>')
def ver_artigo(slug):
    artigo = ler_artigo_md(slug)
    if not artigo:
        abort(404)
    return render_template('artigo.html', artigo=artigo)

@app.route('/contato', methods=['GET', 'POST'])
@limiter.limit("5 per minute", methods=["POST"])
def contato():
    assunto_pre = request.args.get('assunto', 'geral')
    status_envio = None
    mensagem_retorno = None

    if request.method == 'POST':
        # Bloqueia bots que preenchem o campo oculto
        if request.form.get('website'):
            return render_template(
                'contato.html',
                assunto_pre=assunto_pre,
                status_envio='ok',
                mensagem_retorno='Mensagem enviada com sucesso!'
            )

        nome = request.form.get('nome', '').strip()
        email_usuario = request.form.get('email', '').strip()
        assunto = request.form.get('assunto', 'Contato').strip()
        mensagem = request.form.get('mensagem', '').strip()

        if not nome or not email_usuario or not mensagem:
            status_envio = 'erro'
            mensagem_retorno = 'Por favor, preencha todos os campos obrigatórios.'
        else:
            resend_api_key = os.environ.get('RESEND_API_KEY')
            email_destino = os.environ.get('EMAIL_DESTINO') or os.environ.get('SMTP_USER')

            if resend_api_key and email_destino:
                try:
                    payload = {
                        "from": "Escudo Digital Cidadão <onboarding@resend.dev>",
                        "to": [email_destino],
                        "reply_to": email_usuario,
                        "subject": f"[Escudo Cidadão] {assunto} - {nome}",
                        "text": (
                            f"Nova mensagem recebida pelo portal Escudo Digital Cidadão:\n\n"
                            f"Nome: {nome}\n"
                            f"E-mail: {email_usuario}\n"
                            f"Assunto: {assunto}\n\n"
                            f"Mensagem:\n{mensagem}\n"
                        )
                    }

                    req = urllib.request.Request(
                        "https://api.resend.com/emails",
                        data=json.dumps(payload).encode("utf-8"),
                        headers={
                            "Authorization": f"Bearer {resend_api_key}",
                            "Content-Type": "application/json",
                            "User-Agent": "EscudoDigitalCidadao/1.0"
                        },
                        method="POST"
                    )

                    with urllib.request.urlopen(req, timeout=10) as resposta:
                        if 200 <= resposta.status < 300:
                            status_envio = 'ok'
                            mensagem_retorno = '✅ Mensagem enviada com sucesso! Retornaremos o contato pelo e-mail informado.'
                        else:
                            status_envio = 'erro'
                            mensagem_retorno = '⚠️ Não foi possível enviar agora. Tente novamente em alguns instantes.'

                except urllib.error.HTTPError as e:
                    detalhe = e.read().decode("utf-8", errors="ignore")
                    print(f"[ERRO CONTATO API] HTTP {e.code}: {detalhe}", flush=True)
                    status_envio = 'erro'
                    mensagem_retorno = '⚠️ Não foi possível enviar agora. Tente novamente em alguns instantes.'
                except Exception as e:
                    print(f"[ERRO CONTATO API] {e}", flush=True)
                    status_envio = 'erro'
                    mensagem_retorno = '⚠️ Não foi possível enviar agora. Tente novamente em alguns instantes.'
            else:
                print(f"[CONTATO RECEBIDO] {nome} ({email_usuario}) | {assunto}: {mensagem}", flush=True)
                status_envio = 'ok'
                mensagem_retorno = '✅ Mensagem registrada com sucesso! (Configure RESEND_API_KEY e EMAIL_DESTINO no Render para receber por e-mail).'

    return render_template(
        'contato.html',
        assunto_pre=assunto_pre,
        status_envio=status_envio,
        mensagem_retorno=mensagem_retorno
    )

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
        ('/ferramentas/cnpj', '0.9', 'monthly'),
        ('/ferramentas/ip', '0.9', 'monthly'),
        ('/contato', '0.7', 'monthly'),
        ('/politica-de-privacidade', '0.5', 'yearly'),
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

@app.route('/politica-de-privacidade')
def politica_privacidade():
    return render_template('privacidade.html')

@app.route('/robots.txt')
def robots_txt():
    return send_from_directory(os.path.dirname(os.path.abspath(__file__)), 'robots.txt'), 200, {'Content-Type': 'text/plain'}


@app.route('/analise', methods=['POST'])
@limiter.limit("10 per minute")
def analise_site():
    url_digitada = request.form.get('url', '').strip()
    dominio = normalizar_dominio(url_digitada)

    if not dominio or '.' not in dominio:
        return render_template(
            'whois.html',
            alerta="⚠️ Endereço inválido. Digite um domínio válido (ex: loja-exemplo.com.br).",
            classe_alerta="alert-warning",
            url_testada=url_digitada,
            mostrar_analise=True
        )

    em_cache = cache_whois.get(dominio)
    if em_cache:
        alerta, classe_alerta = em_cache
        print(f"[CACHE HIT] WHOIS: {dominio}", flush=True)
    else:
        try:
            dados_dominio = whois.whois(dominio)
            data_criacao = dados_dominio.creation_date

            if isinstance(data_criacao, list):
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

            cache_whois.set(dominio, (alerta, classe_alerta))
            print(f"[WHOIS CALL] Domínio: {dominio}", flush=True)

        except Exception as e:
            print(f"Erro real do WHOIS: {e}", flush=True)
            alerta = "ERRO NA ANÁLISE: Não foi possível verificar o registro. Não insira seus dados."
            classe_alerta = "alert-danger"

    return render_template(
        'whois.html',
        alerta=alerta,
        classe_alerta=classe_alerta,
        url_testada=dominio,
        mostrar_analise=True
    )


@app.route('/baixar_cartilha', methods=['POST'])
@limiter.limit("5 per hour")
def baixar_cartilha():
    nome = (request.form.get('nome') or '').strip()
    email = (request.form.get('email') or '').strip()
    cidade = (request.form.get('cidade') or '').strip()

    if not nome or not email or not cidade:
        return "Preencha nome, e-mail e cidade para baixar a cartilha.", 400

    if '@' not in email or '.' not in email.split('@')[-1]:
        return "Informe um endereço de e-mail válido para baixar a cartilha.", 400

    caminho_pdf = os.path.join(app.root_path, 'cart', 'cartilha.pdf')
    if not os.path.isfile(caminho_pdf):
        print(f"[ERRO CARTILHA] Arquivo não encontrado em {caminho_pdf}", flush=True)
        abort(404)

    ip_visitante = (request.remote_addr or '').strip()[:50]
    hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    try:
        novo_registro = Cidadao(
            nome=nome[:150],
            email=email[:150],
            cidade=cidade[:100],
            ip=ip_visitante,
            data_acesso=hora,
        )
        db.session.add(novo_registro)
        db.session.commit()
        print(
            f"[CADASTRO REALIZADO] {nome[:150]} de {cidade[:100]} salvos no banco. Iniciando download do PDF.",
            flush=True
        )
    except Exception as e:
        db.session.rollback()
        print(f"[ERRO BANCO CARTILHA] {e}", flush=True)
        return (
            "Não foi possível registrar a solicitação agora. Tente novamente em instantes.",
            500,
        )

    return send_file(
        caminho_pdf,
        as_attachment=True,
        download_name='cartilha-escudo-digital-cidadao.pdf'
    )



@app.route('/admin_relatorio')
def admin_relatorio():
    senha_secreta = os.environ.get('ADMIN_SENHA')
    senha_informada = request.args.get('senha', '')

    if not senha_secreta or not hmac.compare_digest(senha_informada, senha_secreta):
        abort(403)

    todos_cidadaos = Cidadao.query.order_by(Cidadao.id.desc()).all()
    return render_template('admin.html', cidadaos=todos_cidadaos)

@app.errorhandler(429)
def limite_excedido(e):
    return (
        "Muitas requisições em pouco tempo. Aguarde alguns instantes e tente novamente.",
        429,
    )

if __name__ == '__main__':
    app.run(debug=True)