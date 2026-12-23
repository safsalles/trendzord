"""A base: um arquivo por dia, com os números originais de cada fonte."""
import json
import os


def caminho(pasta, dia):
    return os.path.join(pasta, f"{dia}.json")


def ler(pasta, dia):
    """Dados do dia. Vazio se ainda não existe; arquivo ilegível é erro, para não ser sobrescrito."""
    if not os.path.exists(caminho(pasta, dia)):
        return {}
    with open(caminho(pasta, dia), encoding="utf-8") as f:
        return json.load(f)


def gravar(pasta, dia, dados):
    """Grava por troca: se a execução cair no meio, o arquivo antigo continua inteiro."""
    os.makedirs(pasta, exist_ok=True)
    temporario = caminho(pasta, dia) + ".tmp"
    with open(temporario, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dados, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    os.replace(temporario, caminho(pasta, dia))
