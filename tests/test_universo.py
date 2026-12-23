import datetime as dt

import pytest

from coletar import completar_universo
from montar import compacto
from radar import base, temas, universo
from radar.assuntos import montar, vezes
from radar.periodos import resumir

DIA, HOJE = dt.date(2026, 12, 22), dt.date(2026, 12, 23)


def coletar(paginas, membros, marcas=None, acessos=None, valores=None):
    return universo.coletar(paginas, DIA, membros, lambda p, ano: marcas or {}, lambda ts, q: {t: {"pageviews": {"2026-12-21": (valores or {}).get(t, 0), "2026-12-22": None}} for t in ts},
                            acessos or (lambda t, dia: [90, 40, [40] * 6 + [90]]), pausa=0)


def test_elenco_vem_inteiro_e_marca_as_mais_lidas():
    m = lambda f: {"Coutinho": "futebolista", "Rayan": "futebolista"} if f[0] == "modelo:Elenco CR Vasco da Gama" else {}
    u = coletar(["Coutinho", "Natal"], m, {"Coutinho": {"Vasco": "Ex-jogadores"}})
    assert u["marcas"] == {"Coutinho": {"Vasco": "Elenco"}, "Rayan": {"Vasco": "Elenco"}}  # o elenco atual manda
    assert u["paginas"] == [["Rayan", 90, 40, [40] * 6 + [90], "futebolista"]]


def test_o_proprio_clube_nao_entra_no_elenco():
    m = lambda f: {"Club de Regatas Vasco da Gama": ""} if f[0] == "modelo:Elenco CR Vasco da Gama" or f[0] == "Club de Regatas Vasco da Gama" else {}
    assert coletar(["Club de Regatas Vasco da Gama"], m)["marcas"] == {"Club de Regatas Vasco da Gama": {"Vasco": "Clube e jogos"}}


def test_categoria_grande_traz_so_as_mais_lidas():
    m = lambda f: {f"J{n}": "" for n in range(20)} if "Futebolistas do Club de Regatas Vasco da Gama" in f else {}
    u = coletar([], m, valores={f"J{n}": n for n in range(20)})
    assert [p[0] for p in u["paginas"]] == [f"J{n}" for n in range(19, 5, -1)]
    assert set(u["marcas"]) == {p[0] for p in u["paginas"]}


def test_uma_pagina_com_erro_nao_derruba_mas_a_maioria_sim():
    m = lambda f: {"A": "", "B": "", "C": ""} if f[0] == "modelo:Elenco CR Vasco da Gama" else {}

    def acessos(ruins):
        def f(t, dia):
            if t in ruins:
                raise ValueError
            return [5, 5, [5] * 7]
        return f
    assert len(coletar([], m, acessos=acessos("A"))["paginas"]) == 2
    with pytest.raises(ValueError):
        coletar([], m, acessos=acessos("AB"))


def test_universo_roda_uma_vez_no_dia_mais_recente_com_wikipedia(tmp_path):
    ontem = HOJE - dt.timedelta(days=1)
    base.gravar(tmp_path, HOJE, {"dia": str(HOJE)})
    base.gravar(tmp_path, ontem, {"dia": str(ontem), "wikipedia": {"dia": "2026-12-21", "paginas": [["Wikipédia:Ajuda", 9], ["Pix", 5]]}})
    pedidos = []
    busca = lambda p, dia: pedidos.append((p, dia)) or {"marcas": {}, "paginas": []}
    for _ in range(2):
        assert completar_universo(tmp_path, HOJE, busca) == (ontem, 0)
    assert pedidos == [(["Pix"], dt.date(2026, 12, 21))]


def dia_com_universo():
    return {"google": {"termos": [["rayan", 2000, 0, 300, [17], []]]},
            "wikipedia": {"dia": "2026-12-22", "paginas": [["Romário", 600]], "descricoes": {"Romário": "ex-futebolista brasileiro"}, "normal": {"Romário": 500}},
            "universo": {"marcas": {"Romário": {"Vasco": "Ex-jogadores"}, "Rayan": {"Vasco": "Elenco"}, "Coutinho": {"Vasco": "Elenco"}},
                         "paginas": [["Rayan", 50, 40, [40] * 7, "futebolista brasileiro"], ["Coutinho", 300, 100, [100] * 6 + [300], "futebolista brasileiro"]]}}


def test_assunto_ganha_o_interesse_e_so_fica_a_parte_quem_nao_esta_em_nenhuma_lista():
    a = {x["nome"]: x for x in montar(dia_com_universo())[0]}
    assert set(a) == {"Romário", "Rayan", "Coutinho"}
    assert all("Vasco" in x["interesses"] for x in a.values())
    assert a["Rayan"]["termos"] == ["rayan"] and not a["Rayan"]["extra"]  # a busca do Google se junta à página
    assert a["Coutinho"]["extra"] and not a["Romário"]["extra"]


def test_pagina_a_parte_usa_os_proprios_acessos_na_semana():
    assuntos = montar(dia_com_universo())[0]
    r = {x["a"]["nome"]: x for x in resumir(HOJE, {HOJE: assuntos}, {HOJE: {"g", "w"}})}
    assert r["Coutinho"]["semana"] == r["Coutinho"]["hoje"] and r["Coutinho"]["selo"] == "subindo"
    d = compacto(r["Coutinho"], ())
    assert d["ex"] == 1 and d["g"] == "Esporte" and d["sb"] == "Vasco" and d["i"] == {"Vasco": "Elenco"} and d["f"] == 3 and d["md"] == 100
    assert "ex" not in compacto(r["Romário"], ())


@pytest.mark.parametrize("busca,acessos,normal,x", [
    (None, 5000, 100, 50), (None, 500, 500, 1), (None, 60, 10, .6),  # página pequena demais não conta como alta
    (["a", 200_000, 0, 1000], 0, None, 11), (["a", 100, 0, 1000], 0, None, .1),
    (["a", 200_000, 0, 300], 19_338, 19_338, 1.6), (None, 0, None, None), (None, 700, None, None)])
def test_vezes_acima_do_normal(busca, acessos, normal, x):
    v = vezes(busca, acessos, normal)
    assert v is None if x is None else v == pytest.approx(x, abs=.01)


def test_parte_de_quem_entrou_pela_descricao():
    b = lambda i, nome, desc="": universo.bloco(i, {}, nome, desc)
    assert b("Livros", "Duna", "romance de Frank Herbert") == "Outros livros" and b("Livros", "Ruth Rocha", "escritora brasileira") == "Autores"
    assert b("Análise de dados e IA", "Ipca 15") == "Estatística e análise" and b("Análise de dados e IA", "Nvidia") == "Inteligência artificial"


def test_todo_interesse_tem_blocos_e_todo_assunto_cai_em_um():
    assert set(universo.BLOCOS) == set(temas.INTERESSES) - {"Futebol"}
    assert all(len(b) <= 7 for b in universo.BLOCOS.values()) and set(universo.BLOCOS) <= set(temas.GRUPO_DE)
    for i, blocos in universo.BLOCOS.items():
        for desc in ("", "ator", "escritora brasileira", "pintor", "designer"):
            assert universo.bloco(i, {}, "", desc) in [b[0] for b in blocos]
