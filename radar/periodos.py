"""Compara os dias: média da semana, novo, subindo, caindo e dias seguidos."""
import datetime as dt

from radar.regua import pontos


def ligar(dias):
    """Reconhece o mesmo assunto em dias diferentes. `dias` é {data: [assuntos]}. Cada assunto entra uma vez por dia."""
    grupos, indice = [], {}
    for data in sorted(dias, reverse=True):
        for a in dias[data]:
            g = next((g for c in a["chaves"] for g in indice.get(c, []) if data not in g), None)
            if g is None:
                g = {}
                grupos.append(g)
            g[data] = a
            for c in a["chaves"]:
                if not any(x is g for x in indice.setdefault(c, [])):
                    indice[c].append(g)
    return grupos


def total(a):
    return sum(a["pontos"].values()) if a else 0


def selo(antes, agora):
    return "novo" if not antes else "subindo" if agora >= 1.2 * antes else "caindo" if agora <= .8 * antes else ""


def resumir(data, dias, fontes):
    """Assuntos vistos no dia `data`. `fontes` é {data: {"g", "w"}}: quais fontes responderam em cada dia.

    Devolve [{"a": assunto mais recente, "hoje": pontos ou None, "semana": média diária, "dias": em quantos apareceu,
              "selo", "delta", "seguidos"}].
    """
    ate = {d: v for d, v in dias.items() if d <= data}
    janela = [d for d in ate if d > data - dt.timedelta(days=7)]
    quantos = {f: sum(f in fontes[d] for d in janela) for f in "gw"}
    ontem = data - dt.timedelta(days=1)
    comparavel = ontem in ate and fontes[ontem] == fontes[data]
    vistos = {c for a in ate.get(ontem, []) for c in a["chaves"]}
    saida = []
    for g in ligar(ate):
        na = [d for d in g if d in janela]
        if not na:
            continue
        hoje = g.get(data)
        r = {"a": g[max(na)], "hoje": hoje["pontos"] if hoje else None, "dias": len(na), "selo": "", "delta": None, "seguidos": 0,
             "semana": {f: sum(g[d]["pontos"].get(f, 0) for d in na) / quantos[f] for f in "gw" if any(f in g[d]["pontos"] for d in na)}}
        if hoje:
            d = data
            while d in g:
                r["seguidos"] += 1
                d -= dt.timedelta(days=1)
            # se ontem ele estava dentro de um assunto maior, não é novo e não há número igual para comparar
            if comparavel and (ontem in g or not vistos & set(hoje["chaves"])):
                antes, agora = total(g.get(ontem)), total(hoje)
                r["delta"] = agora - antes
                r["selo"] = selo(antes, agora)
        u = r["a"].get("extra")
        if u and hoje:  # não entra na coleta todo dia, então a comparação sai dos acessos da própria página
            r["semana"] = pontos(0, sum(u[-quantos["w"]:]) / quantos["w"])
            r["delta"], r["seguidos"], r["dias"] = total(hoje) - total({"pontos": pontos(0, u[-2])}), 0, 0
            r["selo"] = selo(u[-2], u[-1]).replace("novo", "")
        saida.append(r)
    return saida
