"""Completa a base de hoje. Pode rodar quantas vezes quiser: só busca o que falta."""
import datetime as dt
import sys

from radar import base, google, temas, wikipedia

BRASILIA = dt.timezone(dt.timedelta(hours=-3))


def agora():
    return dt.datetime.now(BRASILIA).isoformat(timespec="minutes")


def enriquecer(d, guardar, descrever=wikipedia.descricoes, buscar_historicos=wikipedia.historicos):
    """Junta às páginas a descrição curta e 60 dias de acessos. Guarda a cada etapa, para não pedir de novo."""
    w = d["wikipedia"]
    paginas = {p: v for p, v in w["paginas"] if not wikipedia.INTERNA.search(p)}
    if "descricoes" not in w:
        w["descricoes"] = descrever(list(paginas))
        guardar()
    if "historico" not in w:
        buscas = {temas.norm(t[0]) for t in d.get("google", {}).get("termos", [])}
        quais = {p: v for i, (p, v) in enumerate(paginas.items()) if i < 100 or temas.norm(p) in buscas}
        w["historico"] = buscar_historicos(quais, dt.date.fromisoformat(w["dia"]))
        guardar()


def completar(pasta, hoje, buscar_google=google.coletar, buscar_wiki=wikipedia.mais_lidas, enriquecer=enriquecer):
    """Grava a cada fonte e devolve a lista de falhas."""
    falhas = []
    dados = base.ler(pasta, hoje)
    dados.setdefault("dia", str(hoje))

    if "google" not in dados:
        try:
            dados["google"] = {"coletado_em": agora(), "termos": buscar_google()}
            base.gravar(pasta, hoje, dados)
        except Exception as e:
            falhas.append(f"Google Trends: {type(e).__name__}: {e}")

    for atras in range(3):  # a Wikipédia publica com atraso, e dias recentes ainda podem ser completados
        dia = hoje - dt.timedelta(days=atras)
        d = dados if atras == 0 else base.ler(pasta, dia)
        if atras and not d:
            continue
        ontem = dia - dt.timedelta(days=1)
        if "wikipedia" in d:
            falhas += completar_paginas(pasta, dia, d, enriquecer)
            continue
        try:
            paginas = buscar_wiki(ontem)
        except Exception as e:
            falhas.append(f"Wikipédia de {ontem}: {type(e).__name__}: {e}")
            continue
        if paginas is None:
            if atras == 2:  # três dias depois já deveria existir
                falhas.append(f"Wikipédia de {ontem}: continua sem publicação")
            else:
                print(f"Wikipédia de {ontem}: ainda não publicada")
            continue
        d["wikipedia"] = {"dia": str(ontem), "paginas": paginas}
        base.gravar(pasta, dia, d)
        falhas += completar_paginas(pasta, dia, d, enriquecer)
    return falhas


def completar_paginas(pasta, dia, d, enriquecer):
    try:
        enriquecer(d, lambda: base.gravar(pasta, dia, d))
        return []
    except Exception as e:
        return [f"Descrição e histórico das páginas de {dia}: {type(e).__name__}: {e}"]


if __name__ == "__main__":
    hoje = dt.datetime.now(BRASILIA).date()
    falhas = completar("base", hoje)
    d = base.ler("base", hoje)
    print(f"{hoje}: {len(d.get('google', {}).get('termos', []))} buscas, {len(d.get('wikipedia', {}).get('paginas', []))} páginas")
    for f in falhas:
        print("FALHA", f)
    sys.exit(1 if falhas else 0)
