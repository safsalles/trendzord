import re

import pytest

import montar
from radar import ideias, temas


def a(nome, descricao="", sub="Outros assuntos", fora=5.0, pontos=5.0, **k):
    return {"nome": nome, "descricao": descricao, "sub": sub, "fora": fora, "pontos": pontos, "termos": [], "paginas": [], "ligadas": [], **k}


@pytest.mark.parametrize("nome,desc,sub,ligadas,tipo", [
    ("Avengers: Doomsday", "filme de 2026 dirigido por Anthony e Joe Russo", "Filmes", [], "filme"),
    ("Avengers: Secret Wars", "futuro filme para 2027, dirigido por Anthony", "Filmes", [], "filme que vai estrear"),
    ("Sefaz bahia", "", "Economia", ["consultar ipva 2027"], "imposto"), ("Calendário bolsa família 2027", "", "Política", [], "benefício"),
    ("AMBEV", "empresa brasileira de bebidas", "Economia", [], "marca"), ("Inter x Lazio", "clube italiano", "Jogos e clubes", [], "partida"),
    ("Neymar", "futebolista brasileiro", "Jogadores e técnicos", [], "jogador"), ("Natal", "comemoração anual", "Datas e religião", [], "data"),
    ("Filha Leonardo Cantor", "", "Música", [], None), ("Supercopa da Itália", "competição que marca a abertura do campeonato", "Jogos e clubes", [], None),
    ("Morro de São Paulo", "cidade brasileira", "Países e cidades", [], "cidade"), ("Fulano morreu", "cantor", "Música", [], None),
    ("Lotofacil 3861", "", "Vida prática", [], "loteria"),
    ("Orlando Bloom", "ator britânico", "Filmes", [], None), ("Luciano Hang", "empresário brasileiro", "Economia", [], None),
    ("Morte de Clint Eastwood", "ator", "Filmes", [], None), ("Frankie Valli", "cantor norte-americano (1934–2026)", "Música", [], None),
])
def test_tipo_do_assunto(nome, desc, sub, ligadas, tipo):
    t = ideias.tipo(nome, desc, sub, ligadas)
    assert (t and t[0][0]) == tipo


def test_so_entra_o_que_passou_do_normal_e_ideia_nao_se_repete():
    f = [a(f"Filme {i}", "filme de 2026", "Filmes", fora=3 + i) for i in range(6)] + [a("Parado", "empresa", fora=1.9)]
    for p in ideias.PERFIS:
        r = ideias.ideias(f, p)
        assert len(r) == 2 and len({x["ideia"] for x in r}) == 2 and r[0]["assunto"]["nome"] == "Filme 5"

    placar = [a("Lakers x Heat", sub="Basquete"), a("Inter x Lazio", sub="Jogos e clubes"), a("Roma x Milan", sub="Jogos e clubes")]
    ditas = [x["ideia"] for x in ideias.ideias(placar, "design")]
    assert len(ditas) == len(set(ditas)) == 2


@pytest.mark.parametrize("nome", ["Cantor Fulano preso por homicídio", "Suicídio de Fulano", "Doença de Fulano", "Crime no banco Master", "Fulano internado", "Prisão do cantor"])
def test_assunto_triste_nao_vira_ideia(nome):
    assert ideias.tipo(nome, "cantor brasileiro", "Música") is None


def test_o_motivo_pode_estar_so_nos_termos_do_google():
    k = dict(descricao="cantor brasileiro", sub="Música", paginas=["Rogério Flausino"])
    assert ideias.ideias([a("Rogério Flausino", **k)], "design")
    assert not ideias.ideias([a("Rogério Flausino", ligadas=["vídeo íntimo", "power ranger"], **k)], "design")
    assert not ideias.ideias([a("Rogério Flausino", **{**k, "termos": ["flausino video intimo"]})], "dados")


def test_listas_de_hoje_e_da_semana():
    x = lambda nome, hoje, semana, fora, **k: {"hoje": hoje and {"g": hoje}, "semana": {"g": semana}, "a": {"nome": nome, "fora": fora, "vago": False, "fundo": False, "extra": None, "tema": "Outros", **k}}
    hoje, semana = montar.em_alta([x("Novo", 50, 10, 11), x("De sempre", 90, 90, 1), x("Ontem", None, 40, 9), x("Vago", 99, 99, 9, vago=True), x("X", 99, 99, 9, tema=temas.ADULTO)])
    assert hoje == [("Novo", "11x")] and [n for n, _ in semana] == ["De sempre", "Ontem", "Novo"]


def test_busca_usa_o_nome_certo():
    b = ideias.busca
    assert b(a("Avengers", termos=["chris hemsworth"], paginas=["Duna (filme)"]), "filme", "") == "Duna"
    assert b(a("Inter x Lazio na Supercopa", termos=["lazio", "inter x lazio"]), "partida", "") == "inter x lazio"
    assert b(a("Sefaz bahia"), "imposto", "consultar ipva 2027") == "ipva 2027" and b(a("Lotofacil 3861"), "loteria", "") == "Lotofacil"


def test_regras_completas():
    subs = {s for v in temas.SUBTEMAS.values() for s in v}
    for nome, onde, _, perfis in ideias.TIPOS:
        assert set(onde or []) <= subs and perfis and set(perfis) <= set(ideias.PERFIS), nome
        for forca, opcoes in perfis.values():
            assert 1 <= forca <= 3 and all(len(o) == 5 and o[4]("a & b").startswith("http") for o in opcoes), nome


def test_pagina_de_ideias_escapa_o_que_vem_de_fora():
    dados, assuntos = montar.ler_base("base", "assuntos")
    dia = min(dados)
    x = next(x for x in assuntos[dia] if x["nome"] == "Avengers: Doomsday")
    x["nome"], x["explicacao"], x["paginas"] = "<script>alert(1)</script>", '"><img src=x>', ['"><img src=y>']
    html = montar.pagina_ideias(montar.ler_modelo("modelo_ideias.html"), dia, dados, assuntos)
    assert "&lt;script&gt;alert(1)" in html and "<script>alert" not in html and "<img" not in html and "youtube.html" not in html
    assert html.count("</script>") == 1 and "<!--" not in html and f"{dia:%d/%m}" in html
    assert all(len(re.findall('class="id"', s)) == 10 for s in html.split("<section")[1:])
