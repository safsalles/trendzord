import datetime as dt

import pytest

from coletar import completar, enriquecer
from radar import base

HOJE = dt.date(2026, 12, 23)
TERMOS = [["natal", 500, 0, 0, [8], []], ["pix", 200, 0, 0, [3], []]]


def rodar(pasta, google=lambda: TERMOS, wiki=lambda dia: [["Superlua", 10]], enriquecer=lambda d, guardar: None):
    return completar(pasta, HOJE, google, wiki, enriquecer)


def falha(*a):
    raise ValueError("bloqueado")


def test_dia_completo(tmp_path):
    assert rodar(tmp_path) == []
    d = base.ler(tmp_path, HOJE)
    assert d["google"]["termos"] == TERMOS
    assert d["wikipedia"] == {"dia": "2026-12-22", "paginas": [["Superlua", 10]]}


def test_segunda_execucao_nao_muda_nem_busca(tmp_path):
    rodar(tmp_path)
    antes = (tmp_path / "2026-12-23.json").read_bytes()
    assert rodar(tmp_path, falha, falha) == []
    assert (tmp_path / "2026-12-23.json").read_bytes() == antes


def test_google_falha_mas_o_resto_fica_e_depois_completa(tmp_path):
    f = rodar(tmp_path, google=falha)
    assert len(f) == 1 and "Google Trends" in f[0]
    assert "google" not in base.ler(tmp_path, HOJE) and "wikipedia" in base.ler(tmp_path, HOJE)
    assert rodar(tmp_path) == []
    assert base.ler(tmp_path, HOJE)["google"]["termos"] == TERMOS


def test_wikipedia_atrasada_nao_e_erro_e_completa_dias_anteriores(tmp_path):
    ontem = HOJE - dt.timedelta(days=1)
    base.gravar(tmp_path, ontem, {"dia": str(ontem), "google": {"termos": []}})
    assert rodar(tmp_path, wiki=lambda dia: None if dia == ontem else [["X", 1]]) == []
    assert "wikipedia" not in base.ler(tmp_path, HOJE)
    assert base.ler(tmp_path, ontem)["wikipedia"] == {"dia": "2026-12-21", "paginas": [["X", 1]]}
    assert not (tmp_path / "2026-12-21.json").exists()


def test_wikipedia_sem_publicar_por_tres_dias_e_falha(tmp_path):
    antigo = HOJE - dt.timedelta(days=2)
    base.gravar(tmp_path, antigo, {"dia": str(antigo)})
    f = rodar(tmp_path, wiki=lambda dia: None)
    assert len(f) == 1 and "2026-12-20" in f[0]


def test_tudo_falha_nao_cria_arquivo(tmp_path):
    assert len(rodar(tmp_path, falha, falha)) == 2
    assert list(tmp_path.iterdir()) == []


def test_arquivo_corrompido_nao_e_sobrescrito(tmp_path):
    (tmp_path / "2026-12-23.json").write_text("{quebrado", encoding="utf-8")
    with pytest.raises(ValueError):
        rodar(tmp_path)
    assert (tmp_path / "2026-12-23.json").read_text(encoding="utf-8") == "{quebrado"


def test_descricao_e_historico_entram_uma_vez_e_guardam_a_cada_etapa(tmp_path):
    pedidos = []
    descrever = lambda ps: pedidos.append(ps) or {"Pix": "meio de pagamento"}
    serie = lambda acessos, ate: pedidos.append((acessos, ate)) or {"Pix": [1, 2]}
    quebra = lambda d, g: enriquecer(d, g, descrever, falha)
    certo = lambda d, g: enriquecer(d, g, descrever, serie)
    paginas = lambda dia: [["Wikipédia:Página principal", 99], ["Pix", 10]]
    f = rodar(tmp_path, wiki=paginas, enriquecer=quebra)
    assert len(f) == 1 and "histórico" in f[0]
    assert base.ler(tmp_path, HOJE)["wikipedia"]["descricoes"] == {"Pix": "meio de pagamento"}
    assert rodar(tmp_path, falha, falha, certo) == []
    assert base.ler(tmp_path, HOJE)["wikipedia"]["historico"] == {"Pix": [1, 2]}
    assert pedidos == [["Pix"], ({"Pix": 10}, dt.date(2026, 12, 22))]
    assert rodar(tmp_path, falha, falha, certo) == [] and len(pedidos) == 2
