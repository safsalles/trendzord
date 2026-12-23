"""Transforma a coleta de um dia em assuntos com pontos.

Se houver um arquivo revisado do dia (assuntos/AAAA-MM-DD.json), ele manda no nome, na junção e na explicação.
O que ele não cobrir segue a versão simples, com regras fixas.
"""
import re
import statistics

from radar import temas
from radar.regua import WIKIPEDIA, pontos
from radar.wikipedia import INTERNA

_PEQUENAS = set("x de da do dos das e no na nos nas em vs a o para com por".split())
_SIGLAS = set("nfl nba nbb mlb mls psg psv fc sc ec f1 cska qpr gta usa sbt mc ac fk ufc rj sp mg eua inss ipva ipca onu".split())


def titulo(termo, proprio):
    if not proprio:
        return " ".join(w.upper() if w in _SIGLAS else w for w in (termo[:1].upper() + termo[1:]).split(" "))
    return " ".join(w if i and w in _PEQUENAS else w.upper() if w in _SIGLAS else w[:1].upper() + w[1:]
                    for i, w in enumerate(termo.split(" ")))


def conferir(revisado, termos, paginas):
    """Aceita só o que existe na coleta do dia. Devolve (aceitos, avisos)."""
    aceitos, avisos, usados = [], [], set()
    for a in revisado:
        falta = [t for t in a.get("termos", []) if t not in termos] + [p for p in a.get("paginas", []) if p not in paginas]
        if falta:
            avisos.append(f"{a.get('nome')}: recusado, não está na coleta: {', '.join(falta)}")
            continue
        t = [x for x in a.get("termos", []) if ("g", x) not in usados]
        p = [x for x in a.get("paginas", []) if ("w", x) not in usados]
        if not a.get("nome") or not (t or p):
            avisos.append(f"{a.get('nome')}: recusado, sem termo próprio")
            continue
        if a.get("explicacao") and not str(a.get("link", "")).startswith("https://"):
            avisos.append(f"{a['nome']}: explicação recusada, sem link")
            a = {**a, "explicacao": "", "link": ""}
        usados |= {("g", x) for x in t} | {("w", x) for x in p}
        aceitos.append({**a, "termos": t, "paginas": p})
    return aceitos, avisos


def _relacionados(termos, livres):
    """Junta a busca menor na maior quando o Google as relaciona, ou quando a menor repete o nome inteiro da maior
    ("clint eastwood" e "clint eastwood filmes"). As duas precisam ter a mesma categoria."""
    dono, grupos = {}, {}
    n = {t: temas.norm(t) for t in livres}
    ordem = sorted(livres, key=lambda t: (-termos[t][1], len(t), t))
    for t in ordem:
        if t in dono:
            continue
        grupos[t] = [t]
        if t in temas.VAGO:
            continue
        ligadas = {temas.norm(r) for r in termos[t][5]}
        for r in ordem:
            if r in dono or r in grupos or r in temas.VAGO or termos[r][1] > termos[t][1] or termos[r][4][:1] != termos[t][4][:1]:
                continue
            if n[r] in ligadas or n[r] == n[t] or (" " in n[t] and f" {n[t]} " in f" {n[r]} "):
                dono[r] = t
                grupos[t].append(r)
    return list(grupos.values())


PISO = 100  # acessos: abaixo disso o normal é pequeno demais para comparar


def vezes(busca, acessos, normal):
    """Quantas vezes o assunto está acima do normal dele, somando as duas fontes na mesma régua. None se não dá para saber.

    A busca já vem do Google com o quanto subiu: 1.000% quer dizer que o comum era um onze avos do que é hoje.
    """
    hoje, comum = {}, {}
    if busca and busca[3]:
        hoje["g"], comum["g"] = pontos(busca[1])["g"], pontos(busca[1])["g"] * 100 / (100 + busca[3])
    if acessos and normal is not None:
        hoje["w"], comum["w"] = pontos(0, acessos)["w"], 100 * normal / WIKIPEDIA
    return sum(hoje.values()) / max(sum(comum.values()), 100 * PISO / WIKIPEDIA) if hoje else None


def montar(dia, revisado=()):
    """Devolve (assuntos, avisos). Cada assunto traz os pontos por fonte e de onde eles vieram."""
    termos = {}
    for t in dia.get("google", {}).get("termos", []):
        if t[0] not in termos or t[1] > termos[t[0]][1]:
            termos[t[0]] = t
    wiki = dia.get("wikipedia", {})
    paginas = {p: v for p, v in wiki.get("paginas", []) if not INTERNA.search(p)}
    descricao, historico = dict(wiki.get("descricoes", {})), wiki.get("historico", {})
    normal = {**wiki.get("normal", {}), **{p: statistics.median(h) for p, h in historico.items()}}
    uni = dia.get("universo", {})
    marcas, semana = uni.get("marcas", {}), {}
    for p, v, comum, ultimos, desc in uni.get("paginas", []):  # do universo dos interesses, fora das mais lidas do dia
        if p not in paginas:
            paginas[p], normal[p], semana[p], descricao[p] = v, comum, ultimos, desc

    grupos, avisos = conferir(revisado, termos, paginas)
    livres = set(termos) - {t for g in grupos for t in g["termos"]}
    soltas = {p: None for p in paginas if not any(p in g["paginas"] for g in grupos)}
    por_nome = {}
    for p in soltas:
        por_nome.setdefault(temas.norm(p), p)
    for lista in _relacionados(termos, livres):
        g = {"termos": lista, "paginas": []}
        for t in lista:
            p = por_nome.get(temas.norm(t))
            if p in soltas and t not in temas.VAGO:
                esporte = {temas.da_wikipedia(p, descricao.get(p, "")) == "Esporte", termos[t][4][:1] == [17]}
                if "(" not in p or len(esporte) == 1:  # "Alysson (futebolista)" só casa com a busca de esporte
                    g["paginas"].append(p)
                    del soltas[p]
        grupos.append(g)
    grupos += [{"termos": [], "paginas": [p]} for p in soltas]

    saida = []
    for g in grupos:
        ts = sorted(g["termos"], key=lambda t: -termos[t][1])
        ps = sorted(g["paginas"], key=lambda p: -paginas[p])
        buscas, acessos = (termos[ts[0]][1] if ts else 0), (paginas[ps[0]] if ps else 0)
        cat = (termos[ts[0]][4] or [11])[0] if ts else None
        desc = descricao.get(ps[0], "") if ps else ""
        vago = not g.get("nome") and not ps and ts[0] in temas.VAGO
        nome = g.get("nome") or (ps[0] if ps else titulo(ts[0], cat in (17, 4)))
        tema = g.get("tema") or (temas.GOOGLE.get(cat, "Outros") if ts else temas.da_wikipedia(ps[0], desc))
        if tema == "Outros" and ps and not g.get("tema"):
            tema = temas.da_wikipedia(ps[0], desc).replace("Sem tema", "Outros")
        marca = {i: b for p in reversed(ps) for i, b in marcas.get(p, {}).items()} if tema != temas.ADULTO else {}
        a = {
            "id": g.get("id") or temas.norm(nome), "nome": nome, "curto": g.get("curto") or (nome if len(nome.split(" (")[0]) < 4 else nome.split(" (")[0]), "tema": tema,
            "interesses": g["interesses"] if "interesses" in g else [] if vago else temas.interesses(nome, tema, desc, ts),
            "pontos": pontos(buscas, acessos), "buscas": buscas, "acessos": acessos, "termos": ts, "paginas": ps,
            "descricao": desc, "explicacao": g.get("explicacao", ""), "link": g.get("link", ""), "vago": vago,
            "revisado": bool(g.get("nome")),
            "ligadas": [r for r in termos[ts[0]][5] if r not in ts][:4] if ts else [],
        }
        h = next((historico[p] for p in ps if p in historico), None)
        if h:
            a["historico"], a["historico_ate"] = h, wiki["dia"]
        comum = normal.get(ps[0]) if ps else None
        if comum is not None:
            a["normal"] = comum
        x = vezes(termos[ts[0]] if ts else None, acessos, comum)
        if x is not None:
            a["fora"] = x
        a["subiu"] = termos[ts[0]][3] if ts else 0
        a["interesses"] = a["interesses"] + [i for i in marca if i not in a["interesses"]]
        a["marca"] = marca
        # fora das mais lidas: só aparece quando se abre um interesse ou se busca pelo nome
        a["extra"] = semana[ps[0]] if ps and not ts and all(p in semana for p in ps) else None
        # página que se lê todo dia, data ou lista: fica na lista, mas não é assunto em alta para o mapa
        a["fundo"] = not ts and not g.get("nome") and (a.get("fora", 2) < 2 or bool(re.search(r"^(data|ano|letra do .*)$|\blista\b|wikimedia", desc, re.I)))
        # por onde o mesmo assunto é reconhecido em outro dia; termo vago só vale para ele mesmo
        # em ordem de confiança: o identificador, a página e a busca mais fortes, e só depois as outras páginas
        a["chaves"] = list(dict.fromkeys([a["id"]] + [temas.norm(x) for x in ps[:1] + [t for t in ts[:1] if t not in temas.VAGO] + ps[1:]]))
        saida.append(a)
    return sorted(saida, key=lambda a: -sum(a["pontos"].values())), avisos
