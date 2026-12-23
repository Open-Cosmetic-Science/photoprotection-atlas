"""Acesso às fontes abertas: OpenAlex localiza o artigo, o depósito do PMC entrega o texto.

Só biblioteca padrão. Nenhum arquivo do usuário é enviado; saem apenas os DOIs consultados.
"""
import html
import json
import re
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

OPENALEX = "https://api.openalex.org/works/doi:"
S3_PMC = "https://pmc-oa-opendata.s3.amazonaws.com/"
RE_DOI = re.compile(r"10\.\d{4,9}/[^\s;,\"'<>|\]]+")


def extrair_doi(texto):
    """Primeiro DOI do texto, sem a pontuação da frase, ou ''."""
    achado = RE_DOI.search(texto or "")
    if not achado:
        return ""
    doi = achado.group().rstrip(".:*").lower()
    while doi.endswith(")") and doi.count(")") > doi.count("("):
        doi = doi[:-1].rstrip(".:*")
    return doi


def normalizar(texto):
    """Tira acento, pontuação tipográfica e espaço repetido."""
    texto = unicodedata.normalize("NFKD", texto or "")
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    for origem, destino in (("\u2010\u2011\u2012\u2013\u2014\u2212", "-"),
                            ("\u2018\u2019", "'"), ("\u201c\u201d", '"')):
        for c in origem:
            texto = texto.replace(c, destino)
    return re.sub(r"\s+", " ", texto).strip().lower()


def abrir(url, espera=60):
    pedido = urllib.request.Request(url, headers={"User-Agent": "citation-check/1.0"})
    with urllib.request.urlopen(pedido, timeout=espera) as resposta:
        return resposta.read().decode("utf-8", "replace")


def metadados(doi):
    return json.loads(abrir(OPENALEX + urllib.parse.quote(doi)))


def pmcid(meta):
    numero = re.sub(r"\D", "", ((meta.get("ids") or {}).get("pmcid") or "").rsplit("/", 1)[-1])
    return "PMC" + numero if numero else ""


def resumo(meta):
    posicoes = {}
    for palavra, lugares in (meta.get("abstract_inverted_index") or {}).items():
        for lugar in lugares:
            posicoes[lugar] = palavra
    return " ".join([meta.get("title") or ""] + [p for _, p in sorted(posicoes.items())])


def escolher_versao(chaves, identificador, extensao):
    """Chave da versão mais nova de exatamente este artigo, ou ''."""
    padrao = re.compile(rf"{identificador}\.(\d+)/{identificador}\.\1\.{extensao}")
    versoes = [(int(m.group(1)), c) for c in chaves if (m := padrao.fullmatch(c))]
    return max(versoes)[1] if versoes else ""


def texto_pmc(identificador, extensao="txt"):
    # O ponto final impede que PMC123 traga também PMC1234.
    lista = abrir(S3_PMC + "?" + urllib.parse.urlencode(
        {"list-type": "2", "prefix": identificador + ".", "max-keys": "1000"}))
    chave = escolher_versao(re.findall(r"<Key>([^<]+)</Key>", lista), identificador, extensao)
    return abrir(S3_PMC + urllib.parse.quote(chave)) if chave else ""


def baixar(doi, extensao="txt"):
    """Devolve (alcance, texto): 'completo', 'resumo', 'sem_acesso' ou 'falha'.

    'falha' é problema de rede ou de serviço: repita antes de concluir algo.
    """
    try:
        meta = metadados(doi)
        identificador = pmcid(meta)
        texto = texto_pmc(identificador, extensao) if identificador else ""
    except urllib.error.HTTPError as erro:
        return ("sem_acesso" if erro.code == 404 else "falha"), ""
    except (OSError, ValueError):
        return "falha", ""
    if texto:
        return "completo", texto
    if meta.get("abstract_inverted_index"):
        return "resumo", resumo(meta)
    return "sem_acesso", ""


def corpo_xml(xml):
    """Texto do XML do PMC sem a lista de referências. '' quando não há corpo."""
    if "<body" not in xml:
        return ""
    xml = re.sub(r"<ref-list.*?</ref-list>", " ", xml, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", " ", xml))
