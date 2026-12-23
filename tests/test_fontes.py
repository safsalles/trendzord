import datetime as dt
import json
import urllib.error
import urllib.parse

import pytest

from radar import google, wikipedia, youtube


def pagina(n):
    linhas = [[f"t{i}", None, None, [1000 + i], None, None, i * 100, None, 50, [f"t{i}", "outro"], [17]] for i in range(n)]
    return "<html>AF_initDataCallback({key: 'ds:0', hash: '1', data:" + json.dumps([None, linhas]) + ", sideChannel: {}});</html>"


def test_google_le_e_ordena():
    v = google.ler(pagina(60))
    assert len(v) == 60
    assert v[0] == ["t59", 5900, 1059, 50, [17], ["outro"]]


@pytest.mark.parametrize("html", ["<html>captcha</html>", pagina(30), pagina(60).replace("[null", "[quebrado")])
def test_google_estranho_da_erro(html):
    with pytest.raises(ValueError):
        google.ler(html)


def erro(codigo):
    def f(url):
        raise urllib.error.HTTPError(url, codigo, "x", {}, None)
    return f


def test_wikipedia(monkeypatch):
    urls = []
    corpo = json.dumps({"items": [{"articles": [{"article": "Carlos_Tévez", "views": 9, "rank": 1}]}]})
    monkeypatch.setattr(wikipedia, "baixar", lambda u: urls.append(u) or corpo)
    assert wikipedia.mais_lidas(dt.date(2026, 1, 5)) == [["Carlos Tévez", 9]]
    assert urls[0].endswith("/2026/01/05")
    monkeypatch.setattr(wikipedia, "baixar", erro(404))
    assert wikipedia.mais_lidas(dt.date(2026, 1, 5)) is None
    monkeypatch.setattr(wikipedia, "baixar", erro(500))
    with pytest.raises(urllib.error.HTTPError):
        wikipedia.mais_lidas(dt.date(2026, 1, 5))


def video(i, **numeros):
    return {"id": i, "snippet": {"title": "t" + i, "channelTitle": "c", "publishedAt": "2026-12-22T10:00:00Z", "categoryId": "20", "tags": list("abcdefghij")}, "statistics": numeros}


def test_youtube_junta_paginas_sem_repetir_e_esconde_a_chave(monkeypatch):
    monkeypatch.setenv("YOUTUBE_API_KEY", "segredo")
    paginas = {"": {"items": [video("a", viewCount="7", commentCount="2"), video("b")], "nextPageToken": "P2"}, "P2": {"items": [video("b"), video("c", viewCount="1")]}}
    def baixar(url, cabecalhos):
        assert "segredo" not in url and cabecalhos == {"X-Goog-Api-Key": "segredo"} and "regionCode=BR" in url
        return json.dumps(paginas["P2" if "pageToken=P2" in url else ""])
    monkeypatch.setattr(youtube, "baixar", baixar)
    v = youtube.coletar()
    assert [x[0] for x in v] == ["a", "b", "c"]
    assert v[0] == ["a", "ta", "c", "2026-12-22T10:00:00Z", 20, 7, 2, list("abcdefgh"), []]
    assert v[1][5:7] == [0, 0]


def test_youtube_sem_chave_ou_vazio(monkeypatch):
    monkeypatch.delenv("YOUTUBE_API_KEY", raising=False)
    assert youtube.coletar() is None
    monkeypatch.setenv("YOUTUBE_API_KEY", "x")
    monkeypatch.setattr(youtube, "baixar", lambda u, c: "{}")
    with pytest.raises(ValueError):
        youtube.coletar()


def test_wikipedia_em_lote_segue_redirecionamento_e_continuacao(monkeypatch):
    pedidos = []
    respostas = [
        {"query": {"redirects": [{"from": "Tevez", "to": "Carlos Tévez"}], "pages": [{"title": "Carlos Tévez", "description": "futebolista"}, {"title": "Nada"}]}, "continue": {"pvipcontinue": "N"}},
        {"query": {"pages": [{"title": "Carlos Tévez", "pageviews": {"2026-12-20": 5, "2026-12-21": None, "2026-12-22": 7, "2026-12-23": 999}}]}},
    ]
    monkeypatch.setattr(wikipedia, "baixar", lambda u: pedidos.append(urllib.parse.parse_qs(u.split("?")[1])) or json.dumps(respostas[(len(pedidos) - 1) % 2]))
    monkeypatch.setattr(wikipedia.time, "sleep", lambda s: None)
    assert wikipedia.descricoes(["Tevez", "Nada"]) == {"Tevez": "futebolista"}
    assert pedidos[0]["titles"] == ["Tevez|Nada"] and pedidos[1]["pvipcontinue"] == ["N"]
    h = wikipedia.historicos({"Tevez": 8, "Nada": 1}, dt.date(2026, 12, 22))
    assert list(h) == ["Tevez"] and len(h["Tevez"]) == wikipedia.DIAS and h["Tevez"][-3:] == [5, 0, 8]
