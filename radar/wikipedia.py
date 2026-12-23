"""Páginas mais lidas da Wikipédia em português."""
import datetime as dt
import json
import re
import time
import urllib.error
import urllib.parse

from radar.rede import baixar

URL = "https://wikimedia.org/api/rest_v1/metrics/pageviews/top/pt.wikipedia/all-access/{:%Y/%m/%d}"


def mais_lidas(dia):
    """Lista de [página, acessos], ou None se a Wikipédia ainda não publicou o dia."""
    try:
        artigos = json.loads(baixar(URL.format(dia)))["items"][0]["articles"]
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
    return [[a["article"].replace("_", " "), a["views"]] for a in artigos]


# Páginas de navegação da própria Wikipédia: contam acesso, mas não são assunto
INTERNA = re.compile(r"^(Wikipédia|Especial|Ficheiro|Categoria|Ajuda|Portal|Usuário\(a\)|Usuário|Usuária|Predefinição|Discussão|Anexo Discussão|Módulo|MediaWiki|Livro)(\(a\))?( Discussão)?:|^-$", re.I)

PAUSA = 6.5  # segundos: sem identificar quem pede, a Wikipédia aceita 10 pedidos por minuto
DIAS = 60  # o máximo que a consulta em lote devolve


def _pedir(q):
    r = json.loads(baixar("https://pt.wikipedia.org/w/api.php?" + urllib.parse.urlencode({"action": "query", "format": "json", "formatversion": 2, **q})))
    time.sleep(PAUSA)
    return r


def _consultar(titulos, o_que, **extra):
    """Pergunta por 50 páginas de cada vez. Devolve {título pedido: página}, seguindo redirecionamentos."""
    saida = {}
    for i in range(0, len(titulos), 50):
        lote, juntas, destino, segue = titulos[i:i + 50], {}, {}, {}
        while True:
            q = {"prop": o_que, "redirects": 1, "titles": "|".join(lote), **extra, **segue}
            if o_que == "pageviews":
                q["pvipdays"] = DIAS
            r = _pedir(q)
            for x in r["query"].get("normalized", []) + r["query"].get("redirects", []):
                destino[x["from"]] = x["to"]
            for pg in r["query"]["pages"]:
                j = juntas.setdefault(pg["title"], {})
                j.update({**pg, "categories": j.get("categories", []) + pg.get("categories", [])} if "categories" in pg else pg)
            segue = r.get("continue")
            if not segue:
                break
        for t in lote:
            final = t
            for _ in range(3):
                final = destino.get(final, final)
            if final in juntas:
                saida[t] = juntas[final]
    return saida


def descricoes(titulos):
    """O que cada página é, em poucas palavras ("futebolista argentino"). Só as que têm descrição."""
    return {t: p["description"] for t, p in _consultar(titulos, "description").items() if p.get("description")}


def historicos(acessos, ate):
    """Acessos por dia, do mais antigo até `ate`. `acessos` é {página: acessos em `ate`}. Dia sem registro vale zero."""
    dias = [str(ate - dt.timedelta(days=n)) for n in range(DIAS - 1, 0, -1)]
    saida = {}
    for t, p in _consultar(list(acessos), "pageviews").items():
        v = p.get("pageviews") or {}
        if any(v.get(d) for d in dias):
            saida[t] = [v.get(d) or 0 for d in dias] + [acessos[t]]
    return saida
