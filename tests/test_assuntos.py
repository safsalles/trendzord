import datetime as dt

import pytest

from radar import temas
from radar.assuntos import montar
from radar.periodos import resumir
from radar.regua import pontos

D = dt.date(2026, 12, 23)


def dia(termos=(), paginas=(), desc=None, hist=None):
    d = {}
    if termos:
        d["google"] = {"termos": [[t, v, 0, 0, c, r] for t, v, c, r in termos]}
    if paginas:
        d["wikipedia"] = {"dia": "2026-12-22", "paginas": [list(p) for p in paginas], "descricoes": desc or {}, "historico": hist or {}}
    return d


def nomes(lista):
    return [a["nome"] for a in lista]


def test_regua_lider_tipico_da_100_nas_duas_fontes_e_nao_tem_teto():
    assert pontos(200_000, 19_338) == {"g": 100, "w": 100}
    assert pontos(500_000) == {"g": 250}
    assert pontos() == {}


def test_junta_busca_e_pagina_de_mesmo_nome_e_esconde_navegacao():
    a, _ = montar(dia([("carlos tevez", 20_000, [17], [])], [("Wikipédia:Página principal", 9e5), ("Carlos Tévez", 3_000)], {"Carlos Tévez": "futebolista argentino"}))
    assert nomes(a) == ["Carlos Tévez"]
    assert a[0]["pontos"] == pontos(20_000, 3_000)
    assert a[0]["tema"] == "Esporte" and a[0]["interesses"] == ["Futebol"] and a[0]["descricao"] == "futebolista argentino"


def test_nome_com_complemento_so_casa_quando_o_tema_bate():
    pg = [("Alysson (futebolista)", 100)]
    d = {"Alysson (futebolista)": "futebolista brasileiro"}
    assert len(montar(dia([("alysson", 500, [17], [])], pg, d))[0]) == 1
    assert len(montar(dia([("alysson", 500, [4], [])], pg, d))[0]) == 2


def test_junta_relacionados_do_mesmo_tema_sem_somar_duas_vezes():
    a, _ = montar(dia([("clint eastwood", 100_000, [4], ["gran torino", "eleição"]), ("gran torino", 2_000, [4], []), ("eleição", 500, [10], [])]))
    assert nomes(a) == ["Clint Eastwood", "Eleição"]
    assert a[0]["pontos"] == {"g": 50} and a[0]["termos"] == ["clint eastwood", "gran torino"]


def test_junta_quem_repete_o_nome_inteiro_mas_nao_uma_palavra_so():
    a, _ = montar(dia([("clint eastwood", 100_000, [4], []), ("clint eastwood filmes", 20_000, [4], []), ("xuxa", 5_000, [4], []), ("filha da xuxa", 500, [4], [])]))
    assert [x["termos"] for x in a] == [["clint eastwood", "clint eastwood filmes"], ["xuxa"], ["filha da xuxa"]]


def test_palavra_solta_vira_termo_vago_e_nao_engole_as_outras():
    a, _ = montar(dia([("mulher", 5_000, [11], ["ibge"]), ("ibge", 500, [11], [])], [("Mulher", 50)]))
    m = next(x for x in a if x["termos"] == ["mulher"])
    assert m["vago"] and m["interesses"] == [] and len(a) == 3


def test_revisado_manda_e_o_que_nao_existe_e_recusado():
    base = dia([("jogo", 1_000, [17], []), ("pix", 200, [3], [])], [("Pix", 10)])
    rev = [{"id": "tabela", "nome": "Tabela do Brasileirão 2027", "termos": ["jogo"], "tema": "Esporte", "interesses": ["Futebol"], "explicacao": "A CBF divulgou.", "link": "https://x.y"},
           {"nome": "Inventado", "termos": ["não existe"]},
           {"nome": "Repetido", "termos": ["jogo"]},
           {"nome": "Pix", "termos": ["pix"], "paginas": ["Pix"], "explicacao": "sem fonte"}]
    a, avisos = montar(base, rev)
    assert nomes(a) == ["Tabela do Brasileirão 2027", "Pix"]
    assert a[0]["explicacao"] and not a[0]["vago"] and a[1]["explicacao"] == ""
    assert len(avisos) == 3


def test_fora_do_normal_usa_a_mediana_com_piso_de_100():
    a, _ = montar(dia((), [("X", 300), ("Y", 300)], {}, {"X": [100] * 59 + [300], "Y": [2] * 59 + [300]}))
    assert [x["fora"] for x in a] == [3, 3]


@pytest.mark.parametrize("nome,desc,tema,interesse", [
    ("Diego Maradona", "futebolista argentino (1960–2020)", "Esporte", "Futebol"),
    ("The Legend of Zelda", "série de jogos eletrônicos da Nintendo", "Entretenimento", "Jogos"),
    ("Frank Herbert", "escritor de ficção científica americano (1920-1986)", "Entretenimento", "Livros"),
    ("Sérgio da Rocha", "cardeal brasileiro", "Religião", None),
    ("XXX (série de filmes)", "", "Entretenimento", "Filmes"),
    ("Porno (romance)", "", temas.ADULTO, None),
    ("Práticas sexuais entre mulheres", "", temas.ADULTO, None),
    ("Jeffrey Epstein", "criminoso sexual e financista norte-americano", "Crimes", None),
    ("Pornografia", "representação explícita de atos sexuais", temas.ADULTO, None),
    ("Hentai", "Gênero de mangás pornográficos", temas.ADULTO, None),
    ("Fernando Alonso", "automobilista espanhol, bicampeão mundial de Fórmula 1", "Esporte", None),
    ("Elon Musk", "empresário, CEO da Tesla e ex-conselheiro do Presidente dos Estados Unidos", "Economia", None),
    ("Rita Lee", "cantora, compositora, escritora, atriz", "Entretenimento", None),
    ("Tarsila do Amaral", "pintora brasileira", "Entretenimento", "Artes visuais"),
    ("Vasco Morgado", "empresário teatral português", "Economia", None),
    ("Lista de filmes de maior bilheteria", "artigo de lista da Wikimedia", "Entretenimento", "Filmes"),
    ("Qualquer", "", "Sem tema", None),
])
def test_tema_e_interesse_pela_descricao(nome, desc, tema, interesse):
    assert temas.da_wikipedia(nome, desc) == tema
    i = temas.interesses(nome, tema, desc)
    assert interesse in i if interesse else i == []


def test_vasco_e_botafogo_mas_nao_o_navegador_nem_o_de_ribeirao():
    assert "Vasco" in temas.interesses("Recuperação judicial Vasco", "Esporte")
    assert "Botafogo" in temas.interesses("Botafogo x Bahia", "Esporte")
    assert temas.interesses("Club de Regatas Vasco da Gama", "Esporte", "clube poliesportivo brasileiro") == ["Futebol", "Vasco"]
    assert "Botafogo" not in temas.interesses("Botafogo-SP", "Esporte")


def semana(por_dia):
    dias, fontes = {}, {}
    for n, d in por_dia.items():
        data = D - dt.timedelta(days=n)
        dias[data], _ = montar(d)
        fontes[data] = {f for f, c in (("g", "google"), ("w", "wikipedia")) if c in d}
    return {r["a"]["nome"]: r for r in resumir(D, dias, fontes)}


G = lambda *t: dia([(n, v, [4], []) for n, v in t])


def test_semana_e_media_e_dia_ausente_conta_zero():
    r = semana({0: G(("a", 200_000)), 1: G(("a", 100_000), ("b", 200_000)), 7: G(("a", 9e9))})
    assert r["A"]["semana"] == {"g": 75} and r["A"]["dias"] == 2
    assert r["B"]["semana"] == {"g": 50} and r["B"]["hoje"] is None


def test_fonte_que_faltou_num_dia_nao_vira_zero():
    r = semana({0: dia((), [("A", 19_338)]), 1: {**G(("a", 200_000)), **dia((), [("A", 19_338)])}})
    assert r["A"]["semana"] == {"g": 100, "w": 100}
    assert r["A"]["selo"] == "" and r["A"]["delta"] is None  # dias com fontes diferentes não se comparam


def test_selos_e_dias_seguidos():
    r = semana({0: G(("a", 200_000), ("b", 100_000), ("c", 1_000), ("d", 1_000)), 1: G(("a", 100_000), ("b", 200_000), ("d", 1_000)), 2: G(("a", 100_000), ("d", 9)), 4: G(("a", 9))})
    assert [r[x]["selo"] for x in "ABCD"] == ["subindo", "caindo", "novo", ""]
    assert r["A"]["seguidos"] == 3 and r["C"]["seguidos"] == 1
    assert r["A"]["delta"] == 50


def test_mesmo_assunto_entra_uma_vez_por_dia():
    d = dia([("a", 200_000, [4], []), ("b", 100_000, [4], [])])
    hoje, _ = montar(d, [{"id": "x", "nome": "X", "termos": ["a"]}])
    ontem, _ = montar(d)
    for a in ontem:
        a["chaves"] = ["x"]  # dois assuntos de ontem parecem o mesmo de hoje
    r = resumir(D, {D: hoje, D - dt.timedelta(days=1): ontem}, {D: {"g"}, D - dt.timedelta(days=1): {"g"}})
    x = next(i for i in r if i["a"]["nome"] == "X")
    assert x["semana"]["g"] == 100 and len(r) == 3


def test_pagina_que_ontem_estava_junto_de_outras_nao_vira_novidade():
    pg = dia((), [("Sérgio da Rocha", 10_000), ("Odilo Scherer", 2_000), ("Arquidiocese", 500)])
    ontem, _ = montar(pg, [{"id": "arcebispo", "nome": "Novo arcebispo", "paginas": ["Arquidiocese", "Odilo Scherer", "Sérgio da Rocha"]}])
    hoje, _ = montar(pg)
    o = D - dt.timedelta(days=1)
    r = {x["a"]["nome"]: x for x in resumir(D, {D: hoje, o: ontem}, {D: {"w"}, o: {"w"}})}
    assert r["Sérgio da Rocha"]["seguidos"] == 2 and r["Sérgio da Rocha"]["delta"] == 0
    assert r["Odilo Scherer"]["selo"] == "" and r["Odilo Scherer"]["delta"] is None


def test_dia_vazio():
    assert montar({}) == ([], [])
    assert resumir(D, {D: []}, {D: set()}) == []


def test_pagina_de_todo_dia_nao_e_assunto_em_alta():
    d = dia([("brasil", 500, [11], [])], [("Brasil", 300), ("YouTube", 300), ("Katy Perry", 900), ("22 de dezembro", 900)],
            {"22 de dezembro": "data"}, {"YouTube": [300] * 60, "Katy Perry": [100] * 59 + [900], "22 de dezembro": [100] * 59 + [900]})
    assert {a["nome"]: a["fundo"] for a in montar(d)[0]} == {"Brasil": False, "YouTube": True, "Katy Perry": False, "22 de dezembro": True}
