"""O universo de cada interesse: quem é do Vasco, o que é anime, o que passa na Netflix. Quem diz são as categorias da Wikipédia.

Duas coisas saem daqui: a marca nas páginas que já estão entre as mais lidas e as páginas do universo que ficaram de fora delas.
"""
import datetime as dt
import json
import re
import statistics
import time
import urllib.parse

from radar import temas
from radar.rede import baixar
from radar.wikipedia import INTERNA, _consultar, _pedir

# interesse: [(bloco no mapa, categorias ou "modelo:" com o elenco, quantas páginas buscar além das mais lidas)]. Vale o primeiro bloco que servir
BLOCOS = {
    "Vasco": [
        ("Elenco", ["modelo:Elenco CR Vasco da Gama"], 30),
        ("Ex-jogadores", ["Futebolistas do Club de Regatas Vasco da Gama"], 14),
        ("Técnicos", ["Treinadores do Club de Regatas Vasco da Gama"], 6),
        ("Clube e jogos", ["Club de Regatas Vasco da Gama", "Partidas do Club de Regatas Vasco da Gama", "Dirigentes do Club de Regatas Vasco da Gama",
                           "História do Club de Regatas Vasco da Gama"], 6)],
    "Botafogo": [
        ("Elenco", ["modelo:Elenco Botafogo de Futebol e Regatas"], 30),
        ("Ex-jogadores", ["Futebolistas do Botafogo de Futebol e Regatas"], 10),
        ("Técnicos", ["Treinadores do Botafogo de Futebol e Regatas"], 5),
        ("Clube e jogos", ["Botafogo de Futebol e Regatas", "Partidas do Botafogo de Futebol e Regatas"], 5)],
    "Análise de dados e IA": [
        ("Inteligência artificial", ["Inteligência artificial", "Inteligência artificial generativa", "Chatbots", "Empresas de inteligência artificial"], 9),
        ("Aprendizado de máquina", ["Aprendizagem de máquina"], 6),
        ("Estatística e análise", ["Estatística", "Análise de dados", "Visualização de dados"], 6),
        ("Programação e bancos", ["Linguagens de programação", "Bancos de dados"], 6)],
    "Animes e mangás": [
        ("Shōnen", ["Shōnen"], 10), ("Seinen", ["Seinen"], 7), ("Shōjo", ["Shōjo"], 5),
        ("Autores e filmes", ["Mangakas", "Filmes de anime"], 5)],
    "Artes visuais": [
        ("Obras", ["Pinturas de Leonardo da Vinci", "Pinturas de Vincent van Gogh"], 5),
        ("Artistas", ["Pintores do Brasil", "Pintores da França", "Pintores da Itália", "Pintores do surrealismo", "Pintores do Renascimento",
                      "Escultores do Brasil", "Arquitetos do Brasil"], 10),
        ("Museus", ["Museus de arte do Brasil"], 4)],
    "Design": [
        ("Tipografia", ["Tipografia", "Fontes tipográficas"], 5),
        ("Programas", ["Programas de computador da Adobe", "Editores gráficos"], 5),
        ("Designers", ["Designers do Brasil"], 4),
        ("Design", ["Design", "Design gráfico", "Design de produto"], 8)],
    "Filmes": [
        ("Lançamentos", ["Filmes dos Estados Unidos de {ano}", "Filmes dos Estados Unidos de {proximo}", "Filmes do Brasil de {ano}"], 10),
        ("Atores e diretores", [], 0), ("Outros filmes", [], 0)],
    "Jogos": [
        ("Lançamentos", ["Jogos eletrônicos de {ano}", "Jogos eletrônicos de {proximo}"], 8),
        ("Mundo aberto", ["Jogos eletrônicos de mundo aberto"], 6),
        ("Nintendo", ["Jogos para Nintendo Switch", "Jogos para Nintendo Switch 2"], 6),
        ("PlayStation e PC", ["Jogos para PlayStation 5", "Jogos para Windows"], 6),
        ("Outros jogos", [], 0)],
    "Livros": [
        ("Fantasia e ficção", ["Livros de fantasia", "Livros de ficção científica"], 6),
        ("Viraram filme", ["Livros adaptados para o cinema"], 6),
        ("Romances", ["Romances do Brasil", "Romances dos Estados Unidos", "Romances do Reino Unido"], 7),
        ("Autores", ["Romancistas do Brasil", "Escritores do Brasil", "Poetas do Brasil"], 7),
        ("Outros livros", [], 0)],
    "Séries": [
        ("Netflix", ["Programas da Netflix"], 8), ("HBO", ["Programas da HBO", "Programas da HBO Max"], 6),
        ("Prime Video", ["Programas da Amazon Prime Video"], 5), ("Globoplay", ["Programas do Globoplay"], 5),
        ("Outras séries", [], 0)],
}
# bloco de quem entrou pela descrição e não está em nenhuma das categorias; sem regra aqui, vale o último
CLUBES = {"Club de Regatas Vasco da Gama", "Botafogo de Futebol e Regatas"}  # o elenco cita o próprio clube
_DADOS = re.compile(r"\b(ibge|ipca|datafolha|quaest|atlasintel|estatístic\w*|excel|power bi)\b", re.I)
_PADRAO = {"Filmes": ("Atores e diretores", "Outros filmes"), "Livros": ("Autores", "Outros livros"), "Artes visuais": ("Artistas", "Obras"), "Design": ("Designers", "Design")}
PAUSA = 3  # segundos entre pedidos de acessos por página
PRAZO = 50 * 60  # segundos: depois disso guarda o que já tem
ACESSOS = "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/pt.wikipedia/all-access/user/{}/daily/{:%Y%m%d}/{:%Y%m%d}"


def bloco(interesse, marca, nome, descricao):
    """Em que parte do mapa do interesse o assunto fica."""
    if interesse in marca:
        return marca[interesse]
    if interesse == "Análise de dados e IA":
        return "Estatística e análise" if _DADOS.search(f"{nome} {descricao}") else "Inteligência artificial"
    pessoa, coisa = _PADRAO.get(interesse, (None, BLOCOS[interesse][-1][0]))
    return pessoa if pessoa and temas.profissao(interesse, descricao) and not re.match(r".{0,6}\b(romance|livro)", descricao, re.I) else coisa


def nomes(categorias, ano):
    return [c.format(ano=ano, proximo=ano + 1) for c in categorias]


def membros(fontes):
    """{página: descrição}, das mais lidas para as menos lidas: até 50 das categorias, ou todas as que o elenco cita."""
    if fontes[0].startswith("modelo:"):
        q = {"generator": "links", "titles": "Predefinição:" + fontes[0][7:], "gplnamespace": 0, "gpllimit": 500}
    else:
        q = {"generator": "search", "gsrsearch": 'incategory:"' + "|".join(fontes) + '"', "gsrlimit": 50, "gsrqiprofile": "popular_inclinks_pv"}
    r = _pedir({**q, "prop": "description"})
    pgs = [p for p in r.get("query", {}).get("pages", []) if not p.get("missing") and not INTERNA.search(p["title"])]
    return {p["title"]: p.get("description", "") for p in sorted(pgs, key=lambda p: p.get("index", 0))}


def marcas(paginas, ano):
    """{página: {interesse: bloco}} para as páginas dadas, pelas categorias em que cada uma está."""
    dono = {}
    for i, blocos in BLOCOS.items():
        for ordem, (b, fontes, _) in enumerate(blocos):
            for c in nomes(fontes, ano):
                if not c.startswith("modelo:"):
                    dono.setdefault("Categoria:" + c, []).append((i, ordem, b))
    todas, saida = list(dono), {}
    for n in range(0, len(todas), 50):  # a consulta aceita 50 categorias por vez
        for t, p in _consultar(paginas, "categories", clcategories="|".join(todas[n:n + 50]), cllimit=500).items():
            for c in p.get("categories", []):
                for i, ordem, b in dono.get(c["title"], []):
                    antes = saida.setdefault(t, {}).get(i)
                    if antes is None or ordem < antes[0]:
                        saida[t][i] = (ordem, b)
    return {t: {i: b for i, (_, b) in m.items()} for t, m in saida.items()}


def ultimo_valor(pg):
    v = [x for _, x in sorted((pg.get("pageviews") or {}).items()) if x is not None]
    return v[-1] if v else 0


def acessos(titulo, dia):
    """[acessos no dia, mediana de 60 dias, os últimos 7 dias], ou None se a página não teve registro no dia."""
    u = ACESSOS.format(urllib.parse.quote(titulo.replace(" ", "_"), safe=""), dia - dt.timedelta(days=59), dia)
    v = {x["timestamp"][:8]: x["views"] for x in json.loads(baixar(u))["items"]}
    dias = [v.get(f"{dia - dt.timedelta(days=n):%Y%m%d}", 0) for n in range(59, -1, -1)]
    return [dias[-1], round(statistics.median(dias)), dias[-7:]] if dias[-1] else None


def coletar(paginas, dia, membros=membros, marcas=marcas, consultar=_consultar, acessos=acessos, pausa=PAUSA, prazo=PRAZO):
    """`paginas` são as mais lidas do dia. Devolve {"marcas": {página: {interesse: bloco}}, "paginas": [[página, acessos, normal, 7 dias, descrição]]}."""
    inicio = time.monotonic()
    diz = lambda s: print(f"[{(time.monotonic() - inicio) / 60:.0f} min] {s}", flush=True)
    marca, achadas, escolha = marcas(paginas, dia.year), {}, []
    diz(f"{len(marca)} das mais lidas são de algum interesse")
    conhecidas = set(paginas)
    for i, blocos in BLOCOS.items():
        for b, fontes, quantas in blocos:
            if not fontes:
                continue
            m = membros(nomes(fontes, dia.year))
            novas = []
            for t, desc in m.items():
                if t in CLUBES and b != "Clube e jogos":
                    continue
                if fontes[0].startswith("modelo:"):  # quem está no elenco atual é do elenco, mesmo que também tenha a categoria de jogador
                    marca.setdefault(t, {})[i] = b
                elif i in marca.get(t, {}):
                    continue
                else:
                    marca.setdefault(t, {})[i] = b
                if t not in conhecidas:
                    achadas[t] = desc
                    novas.append(t)
            escolha.append((novas, quantas))
    grandes = list(dict.fromkeys(t for novas, q in escolha if len(novas) > q for t in novas))
    valor = {t: ultimo_valor(p) for t, p in consultar(grandes, "pageviews").items()} if grandes else {}
    ficam = dict.fromkeys(t for novas, q in escolha for t in sorted(novas, key=lambda t: -valor.get(t, 0))[:q])
    saida, erros = [], 0
    diz(f"{len(achadas)} páginas dos interesses fora das mais lidas; peço os acessos de {len(ficam)}")
    for n, t in enumerate(ficam):
        if time.monotonic() - inicio > prazo:
            diz(f"prazo esgotado: faltaram {len(ficam) - n}")
            break
        if n and n % 50 == 0:
            diz(f"{n} de {len(ficam)}, {erros} sem resposta")
        try:
            a = acessos(t, dia)
        except Exception:  # uma página a menos não derruba o resto
            erros += 1
            a = None
        time.sleep(pausa)
        if a:
            saida.append([t, *a, achadas[t]])
    if ficam and erros > len(ficam) / 2:
        raise ValueError(f"{erros} de {len(ficam)} páginas sem resposta")
    vale = conhecidas | {x[0] for x in saida}
    return {"marcas": {t: m for t, m in marca.items() if t in vale}, "paginas": saida}
