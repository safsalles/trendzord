"""Os números do README são os que o código usa, iguais nos dois idiomas."""
import re

from radar import regua


def ler(arquivo):
    return open(arquivo, encoding="utf-8").read()


def numeros(arquivo):
    return sorted(re.findall(r"\d+", ler(arquivo)))


def test_regua_do_readme():
    ponto = lambda n: f"{n:,}".replace(",", ".")
    assert f"{regua.GOOGLE:,} searches" in ler("README.en.md") and f"{regua.WIKIPEDIA:,} views" in ler("README.en.md")
    assert f"{ponto(regua.GOOGLE)} buscas" in ler("README.md") and f"{ponto(regua.WIKIPEDIA)} acessos" in ler("README.md")
    assert regua.pontos(buscas=regua.GOOGLE) == {"g": 100} and regua.pontos(acessos=regua.WIKIPEDIA) == {"w": 100}


def test_mesmos_numeros_nos_dois_idiomas():
    assert numeros("README.md") == numeros("README.en.md")
