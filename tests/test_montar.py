import datetime as dt
import json
import re

import pytest

import montar
from radar import base, temas

HOJE, ONTEM = dt.date(2026, 12, 23), dt.date(2026, 12, 22)
VIDEOS = [["id1", "Trailer | A Lenda de Zelda", "canal", "", 20, 9, 1, []], ["id2", "Clipe", "canal", "", 10, 9, 1, ["Katy Perry"]]]


def dia(data, termos, paginas=()):
    d = {"dia": str(data), "google": {"coletado_em": f"{data}T05:00-03:00", "termos": [[t, v, 0, 0, [4], []] for t, v in termos]}}
    if paginas:
        d["wikipedia"] = {"dia": str(data - dt.timedelta(days=1)), "paginas": [list(p) for p in paginas], "descricoes": {}, "historico": {}}
    return d


def preparar(tmp_path, dias, revisado=None):
    (tmp_path / "a").mkdir()
    for d in dias:
        base.gravar(tmp_path / "b", d["dia"], d)
    if revisado is not None:
        (tmp_path / "a" / f"{HOJE}.json").write_text(revisado, encoding="utf-8")
    return montar.ler_base(tmp_path / "b", tmp_path / "a")


def abrir(html):
    info, dados = re.search(r"const I=(.*?),D=(\[.*?\]),F=\[\[", html, re.S).groups()
    return json.loads(info), {x["n"]: x for x in json.loads(dados)}


def modelo():
    return montar.ler_modelo("modelo.html")


def test_pagina_do_dia_e_do_anterior(tmp_path):
    dados, assuntos = preparar(tmp_path, [dia(HOJE, [("katy perry", 200_000), ("lenda de zelda", 1_000)]), dia(ONTEM, [("katy perry", 100_000)])])
    info, d = abrir(montar.pagina(modelo(), HOJE, dados, assuntos, VIDEOS))
    assert (info["antes"], info["depois"], info["ultimo"], info["dias"], info["youtube"], info["falta"]) == ("2026-12-22", "", 1, 2, 1, ["Wikipédia"])
    k = d["Katy Perry"]
    assert k["d"] == {"g": 100} and k["s"] == {"g": 75} and k["o"] == "subindo" and k["z"] == 2 and k["u"][0] == "id2"
    assert d["Lenda de Zelda"]["u"][0] == "id1" and d["Lenda de Zelda"]["o"] == "novo"
    info, d = abrir(montar.pagina(modelo(), ONTEM, dados, assuntos))
    assert info["depois"] == "2026-12-23" and info["youtube"] == 0 and "u" not in d["Katy Perry"] and "j" not in d["Katy Perry"]


def test_texto_de_fora_nao_vira_codigo_na_pagina(tmp_path):
    mau = "</script><script>alert(1)</script>"
    dados, assuntos = preparar(tmp_path, [dia(HOJE, [(mau, 500)])])
    html = montar.pagina(modelo(), HOJE, dados, assuntos)
    assert html.count("</script>") == 1 and "<script>alert" not in html


def test_youtube_nao_marca_palavra_vaga_nem_pedaco_de_palavra():
    a = {"vago": False, "fundo": False, "termos": ["zelda"], "paginas": [], "interesses": ["Jogos"]}
    assert montar.no_youtube(a, VIDEOS)[0] == "id1"
    assert montar.no_youtube({**a, "termos": ["lenda d"]}, VIDEOS) is None
    assert montar.no_youtube({**a, "termos": ["clip"]}, VIDEOS) is None
    assert montar.no_youtube({**a, "vago": True}, VIDEOS) is None
    assert montar.no_youtube({**a, "fundo": True}, VIDEOS) is None


def test_youtube_uma_palavra_so_vale_para_jogo():
    v = [["id3", "Danilo e Davi - Foi Tudo Por Você", "canal", "", 10, 9, 1, []]]
    a = {"vago": False, "fundo": False, "termos": ["danilo"], "paginas": [], "interesses": ["Futebol"]}
    assert montar.no_youtube(a, v) is None
    assert montar.no_youtube({**a, "termos": ["por você"]}, v) is None
    assert montar.no_youtube({**a, "termos": ["danilo e davi"]}, v)[0] == "id3"


def test_revisado_ilegivel_cai_na_versao_simples(tmp_path, capsys):
    dados, assuntos = preparar(tmp_path, [dia(HOJE, [("katy perry", 500)])], "{quebrado")
    info, d = abrir(montar.pagina(modelo(), HOJE, dados, assuntos))
    assert info["simples"] == 1 and "Katy Perry" in d and "ilegível" in capsys.readouterr().out


def test_historico_leva_a_propria_data_mesmo_se_hoje_nao_tem_wikipedia(tmp_path):
    ontem = dia(ONTEM, [("a", 500)], [("Tarsila", 300)])
    ontem["wikipedia"]["historico"] = {"Tarsila": [1] * 59 + [300]}
    dados, assuntos = preparar(tmp_path, [dia(HOJE, [("a", 500)]), ontem])
    info, d = abrir(montar.pagina(modelo(), HOJE, dados, assuntos))
    assert info["wiki"] == "" and d["Tarsila"]["hf"] == "2026-12-21" and "d" not in d["Tarsila"]
    assert "I.wiki+" not in modelo()


def test_pagina_do_youtube_mostra_o_numero_original_e_nada_de_outra_fonte():
    mau = "</script><script>alert(1)</script>"
    v = [["id1", "Trailer | A Lenda de Zelda", "Canal A", "2026-12-20T10:00:00Z", 1, 1234567, 9, ["cinema"]], ["id2", mau, "B", "2026-12-21T10:00:00Z", 20, 0, 0, []], ["id3", "Subi a torre no ROBLOX!", "C", "2026-12-21T10:00:00Z", 22, 7, 0, []]]
    html = montar.pagina_youtube(montar.ler_modelo("modelo_youtube.html"), v, "2026-12-23T15:00-03:00")
    info, d = abrir(html)
    z = d["Trailer | A Lenda de Zelda"]
    assert z["d"] == {"y": 1234567} and z["t"] == z["sb"] == "Filmes" and z["g"] == "Artes" and "i" not in z and z["c"] == "Trailer"
    assert d[mau]["d"] == {"y": 0} and d[mau]["i"] == {"Jogos": "Outros jogos"}
    assert d["Subi a torre no ROBLOX!"]["i"] == {"Jogos": "Roblox"} and d["Subi a torre no ROBLOX!"]["t"] == "Pessoas e blogs"
    assert html.count("</script>") == 1 and "<script>alert" not in html
    assert "youtube.com/t/terms" in html and "policies.google.com/privacy" in html and "developed-with-youtube" in html
    assert "/*" not in html.split("const I=")[1][:20]


def test_palavra_solta_fica_fora_da_pagina_ate_a_revisao_dar_nome(tmp_path):
    dados, assuntos = montar.ler_base("base", "assuntos")
    dia = min(dados)
    vagos = {a["nome"] for a in assuntos[dia] if a["vago"]}
    assert "Dinheiro" in vagos and not vagos & set(abrir(montar.pagina(modelo(), dia, dados, assuntos))[1])
    revisao = {"autor": "teste", "assuntos": [{"id": "x", "nome": "Notícia do dinheiro", "tema": "Economia", "termos": ["dinheiro"], "paginas": []}]}
    (tmp_path / f"{dia}.json").write_text(json.dumps(revisao), encoding="utf8")
    _, com = montar.ler_base("base", str(tmp_path))
    d = abrir(montar.pagina(modelo(), dia, dados, com))[1]
    assert "Dinheiro" not in d and "Notícia do dinheiro" in d


def test_nome_curto_do_video():
    assert montar.curto("🔥 Clamo Jesus 🙏 #gospel") == "Clamo Jesus"
    assert montar.curto("[AO VIVO] ...") == "AO VIVO"
    assert montar.curto("🔥") == "🔥"


def test_sem_youtube_apaga_a_pagina_velha_e_esconde_a_aba(tmp_path, monkeypatch):
    monkeypatch.setattr(montar.youtube, "coletar", lambda: [["id1", "Clipe", "c", "2026-12-20T10:00:00Z", 10, 5, 1, []]])
    montar.main(tmp_path)
    assert "youtube.html" in (tmp_path / "ideias.html").read_text(encoding="utf-8")
    assert (tmp_path / "youtube.html").exists() and '"pagina_youtube":1' in (tmp_path / "index.html").read_text(encoding="utf-8")
    monkeypatch.setattr(montar.youtube, "coletar", lambda: None)
    montar.main(tmp_path)
    assert not (tmp_path / "youtube.html").exists() and '"pagina_youtube":0' in (tmp_path / "index.html").read_text(encoding="utf-8")


def test_subtema_vale_o_que_aparece_primeiro_na_descricao():
    s = temas.subtema
    assert s("Entretenimento", "Fulana", "atriz e cantora brasileira") == "Filmes"
    assert s("Entretenimento", "Fulana", "cantora e atriz brasileira") == "Música"
    assert s("Entretenimento", "Novela", "telenovela brasileira exibida pela TV Globo") == "TV e novelas"
    assert s("Entretenimento", "Fulano") == "Famosos e outros"
    assert s("Entretenimento", "Zelda", "série de jogos eletrônicos da Nintendo") == "Jogos"
    assert s("Esporte", "Inter x Lazio", "futebolista italiano", ["Futebol"]) == "Jogos e clubes"
    assert s("Esporte", "Neymar", "futebolista brasileiro", ["Futebol"]) == "Jogadores e técnicos"
    assert s("Esporte", "Warriors x Mavericks") == "Basquete"
    assert s("Tema novo", "x") == "Outros assuntos"


@pytest.mark.parametrize("tema,interesses,marca,lugar", [
    ("Esporte", ["Futebol", "Vasco"], {"Vasco": "Elenco"}, "Vasco"),
    ("Esporte", ["Futebol", "Vasco"], {}, "Vasco"),
    ("Esporte", ["Futebol", "Vasco"], {"Vasco": "Ex-jogadores"}, "Jogadores e técnicos"),  # só passou pelo clube
    ("Tecnologia", ["Análise de dados e IA"], {}, "Análise de dados e IA"),
    ("Sem tema", ["Design"], {"Design": "Tipografia"}, "Design"),
    ("Política e governo", ["Livros"], {"Livros": "Autores"}, "Política"),  # político que escreveu livro
    ("Entretenimento", ["Séries"], {"Séries": "Netflix"}, "Séries"),
    ("Conteúdo adulto", ["Filmes"], {"Filmes": "Lançamentos"}, "Conteúdo adulto")])
def test_interesse_mora_dentro_da_categoria(tema, interesses, marca, lugar):
    assert temas.subtema(tema, "Fulano", "futebolista" if tema == "Esporte" else "", interesses, marca) == lugar


def test_todo_tema_cai_num_subtema_que_a_pagina_conhece():
    todos = {*temas.GOOGLE.values(), *(t for t, _ in temas._DESCRICAO), temas.ADULTO, "Sem tema", "Outros"}
    assert all(temas.subtema(t, "nome") in temas.GRUPO_DE for t in todos)
    nomes = [s for v in temas.SUBTEMAS.values() for s in v]
    assert len(nomes) == len(set(nomes))  # a página acha o grupo pelo nome do subtema
    assert max(map(len, temas.SUBTEMAS.values())) <= 8 and max(map(len, [*montar.SUBS_YT.values(), *montar.BLOCOS_YT.values()])) <= 8  # são 8 tons por cor


def test_parte_do_youtube():
    p = montar.parte_yt
    assert p("Jogos", "Construí no Minecraft", "canal", ["roblox"], []) == "Minecraft"  # o título vale mais que a etiqueta
    assert p("Jogos", "Que fase", "canal", ["roblox"], []) == "Roblox"
    assert p("Música", "Clipe", "canal", [], ["Music", "Hip_hop_music"]) == "Rap e trap"
    assert p("Música", "Resenha", "GR6 EXPLODE", ["forró"], []) == "Funk"  # título e canal valem mais que a etiqueta
    assert p("Música", "Hinos de louvor", "canal", [], ["Pop_music"]) == "Gospel"
    assert p("Música", "Clipe", "canal", [], []) == "Outras músicas"


@pytest.mark.parametrize("tema,titulo,generos,lugar", [
    ("Música", "Trailer do Vasco no Roblox", [], "Música"), ("Filmes", "Sekiro | Anime", [], "Animes e mangás"), ("Filmes", "X: Temporada 2", [], "Séries"),
    ("Esporte", "Vasco x Bahia, melhores momentos", [], "Vasco"), ("Esporte", "Gols da rodada", [], "Futebol"), ("Esporte", "Luta do UFC", [], "Outros esportes"),
    ("Notícias", "Jornal da noite", [], "Notícias"), ("Notícias", "OpenAI lança modelo", [], "Análise de dados e IA"),
    ("Pessoas e blogs", "Reagi ao trailer do Blox Fruits", [], "Jogos"), ("Pessoas e blogs", "Análise do trailer do filme de Zelda", ["Action_game"], "Filmes"),
    ("Pessoas e blogs", "Bate coxa", ["Music"], "Música"), ("Pessoas e blogs", "Que dano", ["Role-playing_video_game", "Music"], "Jogos"),
    ("Entretenimento", "O Problema dos 3 Corpos: Temporada 2 | Trailer oficial", [], "Séries"), ("Entretenimento", "Pegadinha", [], "Outros vídeos"),
    ("Pessoas e blogs", "Minha rotina", [], "Pessoas e blogs"), ("Carros", "x", [], "Carros e viagem"), ("Outros", "x", [], "Outros assuntos"),
])
def test_subtema_do_youtube(tema, titulo, generos, lugar):
    assert montar.subtema_yt(tema, titulo, "canal", generos) == lugar


def test_toda_categoria_do_youtube_cai_num_subtema_da_pagina():
    assert all(montar.subtema_yt(t, "x", "y", []) in montar.GRUPO_YT for t in {*montar.CATEGORIAS.values(), "Outros"})
    assert list(montar.SUBS_YT) == list(temas.SUBTEMAS)  # as mesmas categorias do painel, na mesma ordem e cor
    assert set(montar.BLOCOS_YT) <= set(montar.GRUPO_YT)
