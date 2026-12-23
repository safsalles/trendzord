"""Monta o painel em saida/: uma página por dia da base, com os dados dentro. A mais recente também vira index.html."""
import datetime as dt
import json
import os
import re
import sys
from html import escape

from radar import base, ideias, temas, universo, youtube
from radar.assuntos import montar
from radar.periodos import resumir
from radar.regua import GOOGLE, WIKIPEDIA


def ler_base(pasta, revisados):
    """{data: dados} e {data: assuntos}, com os avisos do que foi recusado."""
    dados, assuntos = {}, {}
    for f in sorted(os.listdir(pasta)):
        if not re.fullmatch(r"\d{4}-\d\d-\d\d\.json", f):
            continue
        data = dt.date.fromisoformat(f[:-5])
        d = base.ler(pasta, data)
        rev = []
        try:
            rev = base.ler(revisados, data).get("assuntos", [])
        except ValueError as e:
            print(f"AVISO {data}: arquivo revisado ilegível, usei a versão simples ({e})")
        dados[data] = d
        assuntos[data], avisos = montar(d, rev)
        for a in avisos:
            print(f"AVISO {data}: {a}")
    return dados, assuntos


def fontes_de(d):
    return {f for f, c in (("g", "google"), ("w", "wikipedia")) if c in d}


COMUNS = set("a o as os e de da do das dos em no na nos nas por para pra com um uma eu tu ele ela voce me te se que meu minha seu sua the of and".split())


def no_youtube(a, videos):
    """[id, título] do primeiro vídeo em alta que cita o assunto pelo nome, ou None."""
    if a["vago"] or a["fundo"]:
        return None
    nomes = {temas.norm(x) for x in [*a["termos"], *a["paginas"]] if x not in temas.VAGO}
    # uma palavra só engana ("Danilo", "Terra"): vale apenas para jogo, como Minecraft
    minimo = 1 if "Jogos" in a["interesses"] else 2
    nomes = {n for n in nomes if len(n) >= 5 and len(set(n.split()) - COMUNS) >= minimo}
    for v in videos:
        texto = f" {temas.norm(v[1])} "
        if any(f" {n} " in texto for n in nomes) or nomes & {temas.norm(e) for e in v[7]}:
            return [v[0], v[1]]
    return None


def compacto(r, videos):
    """Só o que a página usa, sem campo vazio."""
    a = r["a"]
    arr = lambda p: {f: round(v, 2) for f, v in p.items()} if p else None
    sb = temas.subtema(a["tema"], a["nome"], a["descricao"], a["interesses"], a["marca"])
    partes = [i for i in universo.BLOCOS if i in a["interesses"] or i == sb]
    d = {"n": a["nome"], "c": a["curto"], "t": a["tema"], "g": temas.GRUPO_DE[sb], "sb": sb, "i": {i: universo.bloco(i, a["marca"], a["nome"], a["descricao"]) for i in partes},
         "d": arr(r["hoje"]), "s": arr(r["semana"]), "ex": int(bool(a["extra"])), "md": round(a["normal"]) if "normal" in a else None, "su": a["subiu"],
         "b": a["buscas"], "a": a["acessos"], "k": a["termos"][:14], "p": a["paginas"], "e": a["explicacao"], "l": a["link"], "x": a["descricao"],
         "r": a["ligadas"], "y": int(a["fundo"]), "o": r["selo"], "z": r["seguidos"], "m": r["dias"], "h": a.get("historico"), "hf": a.get("historico_ate"),
         "f": round(a["fora"], 1) if "fora" in a else None, "u": no_youtube(a, videos) if r["hoje"] else None}
    d = {k: v for k, v in d.items() if v}
    if r["delta"] is not None:
        d["j"] = round(r["delta"], 2)
    return d


def ler_modelo(nome):
    """Modelo da página com o estilo e o mapa, que são os mesmos em todas (a de ideias não tem mapa)."""
    ler = lambda n: open(n, encoding="utf-8").read()
    m = ler(nome)
    return preencher(m, {k: ler(f) for k, f in (("/*ESTILO*/", "estilo.css"), ("/*MAPA*/", "mapa.js")) if k in m})


def preencher(modelo, valores):
    for marca in valores:
        assert modelo.count(marca) == 1, marca
    return re.sub("|".join(map(re.escape, valores)), lambda m: valores[m[0]], modelo)


def js(x):
    return json.dumps(x, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


CATEGORIAS = {1: "Filmes", 2: "Carros", 10: "Música", 15: "Animais", 17: "Esporte", 19: "Viagem", 20: "Jogos", 22: "Pessoas e blogs", 23: "Humor",
              24: "Entretenimento", 25: "Notícias", 26: "Dicas e estilo", 27: "Educação", 28: "Ciência e tecnologia", 30: "Filmes", 44: "Filmes"}


# Página do YouTube: as mesmas categorias do painel. Música abre por gênero e Jogos por jogo
SUBS_YT = {"Entretenimento": ["Música", "Humor", "Outros vídeos"],
           "Artes": temas.SUBTEMAS["Artes"],
           "Esporte": ["Futebol", "Vasco", "Botafogo", "Outros esportes"],
           "Política e economia": ["Notícias", "Análise de dados e IA"],
           "Dia a dia": ["Pessoas e blogs", "Educação e ciência", "Dicas e estilo", "Animais", "Carros e viagem", "Outros assuntos"]}
BLOCOS_YT = {"Música": ["Sertanejo e forró", "Funk", "Gospel", "Rap e trap", "Pagode e samba", "Pop e eletrônica", "K-pop e Ásia", "Outras músicas"],
             "Jogos": ["Roblox", "Minecraft", "Free Fire", "GTA", "Fortnite", "Supercell", "Outros jogos"]}
GRUPO_YT = {s: g for g, v in SUBS_YT.items() for s in v}
_DA_CATEGORIA_YT = {"Entretenimento": "Outros vídeos", "Educação": "Educação e ciência", "Ciência e tecnologia": "Educação e ciência", "Carros": "Carros e viagem", "Viagem": "Carros e viagem"}
_SERIE_YT = re.compile(r"\b(temporada|season)\b", re.I)
_TRAILER_YT = re.compile(r"\b(trailer|teaser)\b", re.I)
_GAMER_YT = re.compile(r"\b(games?|gamer|gameplay|fnaf|beamng|vr)\b", re.I)
_CLIPE_YT = re.compile(r"\b(clipe|lyrics?|letra|official (music )?video)\b", re.I)
_JOGOS_YT = [(s, re.compile(r, re.I)) for s, r in [
    ("Roblox", r"roblox|blox fruits|brookhaven|brainrot|grow a garden|\bbloxd|\brivals\b"), ("Minecraft", r"minecraft|\bmine\b"), ("Free Fire", r"free ?fire|garena"),
    ("GTA", r"\bgta|grand theft"), ("Fortnite", r"fortnite"), ("Supercell", r"clash (royale|of clans)|brawl stars|supercell"),
]]
_MUSICA_YT = [(s, re.compile(r, re.I)) for s, r in [
    ("Gospel", r"gospel|louvor|\bhinos?\b|evangélic"), ("Funk", r"\bfunk\b|\bmc\b|gr6|kondzilla|mandel[ãa]o"),
    ("Sertanejo e forró", r"sertanej|piseiro|forr[óo]|mod[ãa]o|acordeon|vaqueir"), ("Pagode e samba", r"pagode|samba"),
]]
_GENEROS_YT = [("Gospel", "Christian_music"), ("K-pop e Ásia", "Music_of_Asia"), ("Sertanejo e forró", "Country_music"), ("Rap e trap", "Hip_hop_music"),
               ("Pop e eletrônica", "Electronic_music"), ("Pop e eletrônica", "Pop_music"), ("Pop e eletrônica", "Rock_music")]


def parte_yt(sub, titulo, canal, etiquetas, generos):
    """Gênero da música (título, canal e o que o YouTube informa) ou nome do jogo (título e etiquetas)."""
    texto = " | ".join([titulo, canal, *etiquetas])
    if sub == "Jogos":
        return next((s for t in (titulo, texto) for s, r in _JOGOS_YT if r.search(t)), "Outros jogos")
    dito = lambda t: next((s for s, r in _MUSICA_YT if r.search(t)), None)
    informado = next((s for s, g in _GENEROS_YT if g in generos), None)
    return dito(f"{titulo} | {canal}") or informado or dito(texto) or "Outras músicas"


def subtema_yt(tema, titulo, canal, generos):
    """Vale a categoria do YouTube. "Pessoas e blogs" e outras amplas são o padrão de quem publica: aí contam o título e os tópicos do YouTube."""
    nome, i = f"{titulo} | {canal}", temas.interesses(titulo, "Esporte" if tema == "Esporte" else "")
    time = next((x for x in ("Vasco", "Botafogo") if x in i), None)
    if tema in ("Música", "Jogos"):
        return tema
    if tema == "Filmes":
        return "Animes e mangás" if "Animes e mangás" in i or "crunchyroll" in nome.lower() else "Séries" if "Séries" in i or _SERIE_YT.search(titulo) else "Filmes"
    if tema == "Esporte":
        return time or ("Futebol" if "Futebol" in i else "Outros esportes")
    if tema == "Notícias":
        return time or ("Análise de dados e IA" if "Análise de dados e IA" in i else "Notícias")
    jogo = any("game" in g for g in generos)
    if any(r.search(titulo) for _, r in _JOGOS_YT):
        return "Jogos"
    if not jogo and any("Music" in g or g.endswith("_music") for g in generos):
        return "Música"
    if "Animes e mangás" in i:
        return "Animes e mangás"
    if "Filmes" in i:
        return "Filmes"
    if not jogo and _TRAILER_YT.search(titulo):
        return "Séries" if _SERIE_YT.search(titulo) else "Filmes"
    if jogo or "Jogos" in i:
        return "Jogos"
    if time or "Association_football" in generos:
        return time or "Futebol"
    achado = next((x for x in ("Séries", "Livros", "Design", "Artes visuais", "Análise de dados e IA") if x in i), None)
    if achado:
        return achado
    if _GAMER_YT.search(nome):
        return "Jogos"
    if _CLIPE_YT.search(titulo) or any(r.search(nome) for _, r in _MUSICA_YT):
        return "Música"
    s = _DA_CATEGORIA_YT.get(tema, tema)
    return s if s in GRUPO_YT else "Outros assuntos"


def curto(titulo):
    """Nome que cabe na bola: sem emoji, etiqueta nem o que vem depois de barra ou parêntese."""
    s = re.sub(r"#\S+", " ", titulo)
    s = "".join(c for c in s if c.isalnum() or c.isspace() or c in "-–—|()[]'’&.,:!?/+")
    partes = [x.strip(" -–—.,:/") for x in re.split(r"[|()\[\]]", s)]
    s = next((x for x in partes if re.search(r"\w{2}", x)), "")
    return " ".join(s.split()) or titulo


def pagina_youtube(modelo, videos, agora):
    """Só dados do YouTube, como ele os informa: sem somar vídeos, sem nota e sem outra fonte. A regra deles pede isso."""
    linhas = []
    for id_, titulo, canal, publicado, cat, vistas, comentarios, etiquetas, *generos in videos:
        tema = CATEGORIAS.get(cat, "Outros")
        generos = generos[0] if generos else []
        sb = subtema_yt(tema, titulo, canal, generos)
        d = {"id": id_, "n": titulo, "c": curto(titulo), "h": canal, "r": publicado, "t": tema, "g": GRUPO_YT[sb], "sb": sb,
             "i": {sb: parte_yt(sb, titulo, canal, etiquetas, generos)} if sb in BLOCOS_YT else None, "d": {"y": vistas}, "m": comentarios}
        linhas.append({k: v for k, v in d.items() if v})
    info = {"coleta": agora, "grupos": list(SUBS_YT), "subs": SUBS_YT, "blocos": BLOCOS_YT}
    return preencher(modelo, {"/*INFO*/{}": js(info), "/*DADOS*/[]": js(linhas)})


def pagina(modelo, data, dados, assuntos, videos=(), pagina_yt=False):
    """HTML do dia. `videos` só é usado no dia mais recente: a regra do YouTube pede dado atual."""
    d, datas = dados[data], sorted(dados)
    # busca de uma palavra solta ("débito") não diz qual é a notícia: fica na base, fora da página
    linhas = [r for r in resumir(data, assuntos, {k: fontes_de(v) for k, v in dados.items()}) if not r["a"]["vago"]]
    i = datas.index(data)
    info = {
        "dia": str(data), "coleta": d.get("google", {}).get("coletado_em", ""), "wiki": d.get("wikipedia", {}).get("dia", ""),
        "antes": str(datas[i - 1]) if i else "", "depois": str(datas[i + 1]) if i + 1 < len(datas) else "",
        "falta": [n for n, c in (("Google", "google"), ("Wikipédia", "wikipedia")) if c not in d],
        "dias": sum(data - dt.timedelta(days=7) < x <= data for x in datas), "ontem": int(any("j" in compacto(r, ()) for r in linhas)),
        "simples": int(not any(a["revisado"] for a in assuntos[data])), "ultimo": int(i + 1 == len(datas)), "youtube": int(bool(videos)), "pagina_youtube": int(pagina_yt),
        "subs": temas.SUBTEMAS, "grupos": list(temas.SUBTEMAS), "blocos": {i: [b[0] for b in v] for i, v in universo.BLOCOS.items()}, "adulto": temas.ADULTO, "rg": GOOGLE, "rw": WIKIPEDIA,
    }
    return preencher(modelo, {"/*INFO*/{}": js(info), "/*DADOS*/[]": js([compacto(r, videos) for r in linhas])})


COR = dict(zip(temas.SUBTEMAS, (0, 4, 1, 2, 3)))  # a mesma cor de cada categoria no mapa


def _vezes(x):
    return (f"{x:.1f}".removesuffix(".0").replace(".", ",") if x < 9.95 else f"{x:.0f}") + "x"


def _link(u, t):
    return f'<a href="{escape(u)}" target="_blank" rel="noopener noreferrer">{escape(t)}</a>'


def em_alta(linhas, quantos=12):
    """[(nome, número)] de hoje, pelo quanto passou do normal e pelo tamanho, e da semana, pela média de pontos por dia."""
    V = [r for r in linhas if not (r["a"]["vago"] or r["a"]["fundo"] or r["a"]["extra"] or r["a"]["tema"] == temas.ADULTO)]
    pts = lambda r, k: sum(r[k].values())
    hoje = sorted((r for r in V if r["hoje"] and r["a"].get("fora", 0) >= 2), key=lambda r: -ideias.peso(r["a"]["fora"], pts(r, "hoje")))
    semana = sorted(V, key=lambda r: -pts(r, "semana"))
    return [(r["a"]["nome"], _vezes(r["a"]["fora"])) for r in hoje[:quantos]], [(r["a"]["nome"], f"{max(pts(r, 'semana'), 1):.0f}") for r in semana[:quantos]]


def pagina_ideias(modelo, data, dados, assuntos, pagina_yt=False):
    """Ideias de post do dia por profissão, só com as regras de radar/ideias.py."""
    L, linhas = [], resumir(data, assuntos, {k: fontes_de(v) for k, v in dados.items()})
    for r in linhas:
        a = r["a"]
        if r["hoje"] and a.get("fora") and not a["vago"] and not a["fundo"] and a["tema"] not in (temas.ADULTO, "Crimes"):
            sb = temas.subtema(a["tema"], a["nome"], a["descricao"], a["interesses"], a["marca"])
            L.append({**{k: a[k] for k in ("nome", "descricao", "fora", "termos", "paginas", "ligadas", "explicacao")}, "sub": sb, "pontos": sum(r["hoje"].values())})
    secoes = []
    for p in ideias.PERFIS:
        blocos = []
        for x in ideias.ideias(L, p):
            a = x["assunto"]
            texto = a["explicacao"] or (a["descricao"][:1].upper() + a["descricao"][1:]).rstrip(".") + "." * bool(a["descricao"])
            texto = texto or (f"O Google relaciona a: {', '.join(a['ligadas'][:4])}." if a["ligadas"] else "")
            blocos.append(f'<article class="id" style="--k:var(--c{COR[temas.GRUPO_DE[a["sub"]]]})"><div class="q"><b>{escape(a["nome"])}</b><em>{_vezes(a["fora"])} o normal</em> · {escape(a["sub"])}<br>{escape(texto)}</div>'
                          f'<div><h2>{escape(x["ideia"])}</h2><p>{escape(x["como"])}</p><div class="r"><span>{escape(x["formato"])}</span>{_link(x["link"], x["fonte"])}{_link(x["noticia"], "Ver a notícia")}</div></div></article>')
        secoes.append(f'<section id="p-{p}">{"".join(blocos) or "<p>Nenhum assunto deste dia rendeu ideia para esta área.</p>"}</section>')
    itens = lambda v: "".join(f"<li>{_link(ideias.noticia(n), n)}<span>{x}</span></li>" for n, x in v) or "<li>Nada neste dia.</li>"
    hoje, semana = em_alta(linhas)
    dias = sum(data - dt.timedelta(days=7) < x <= data for x in dados)
    nota = f" Por enquanto há {dias} de 7 dias, por isso as duas listas se parecem." if dias < 4 else ""
    return preencher(modelo, {"<!--HOJE-->": itens(hoje), "<!--SEMANA-->": itens(semana), "<!--NOTA-->": nota, "<!--DIA-->": f"{data:%d/%m}", "<!--YT-->": '<a href="youtube.html">YouTube</a>' if pagina_yt else "",
                              "<!--BOTOES-->": "".join(f'<button data-f="{k}">{escape(v)}</button>' for k, v in ideias.PERFIS.items()), "<!--LISTAS-->": "".join(secoes)})


def main(saida="saida"):
    dados, assuntos = ler_base("base", "assuntos")
    if not dados:
        sys.exit("a base está vazia")
    try:
        videos = youtube.coletar() or []
    except Exception as e:  # o sinal do YouTube é um extra: sem ele o painel sai do mesmo jeito
        print(f"AVISO YouTube: {type(e).__name__}")
        videos = []
    modelo = ler_modelo("modelo.html")
    os.makedirs(saida, exist_ok=True)
    ultimo = max(dados)
    for data in dados:
        html = pagina(modelo, data, dados, assuntos, videos if data == ultimo else (), bool(videos))
        for nome in [f"{data}.html"] + (["index.html"] if data == ultimo else []):
            with open(os.path.join(saida, nome), "w", encoding="utf-8", newline="\n") as f:
                f.write(html)
    with open(os.path.join(saida, "ideias.html"), "w", encoding="utf-8", newline="\n") as f:
        f.write(pagina_ideias(ler_modelo("modelo_ideias.html"), ultimo, dados, assuntos, bool(videos)))
    yt = os.path.join(saida, "youtube.html")
    if videos:
        with open(yt, "w", encoding="utf-8", newline="\n") as f:
            f.write(pagina_youtube(ler_modelo("modelo_youtube.html"), videos, dt.datetime.now(dt.timezone(dt.timedelta(hours=-3))).isoformat(timespec="minutes")))
    elif os.path.exists(yt):  # número velho do YouTube não pode ficar no ar
        os.remove(yt)
    com = sum(bool(no_youtube(a, videos)) for a in assuntos[ultimo])
    print(f"{len(dados)} dia(s), último {ultimo}: {len(assuntos[ultimo])} assuntos, {com} também em alta no YouTube, {len(html) // 1024} KB")


if __name__ == "__main__":
    main()
