"""Buscas em alta no Brasil, na página pública do Google Trends."""
import json
import re

from radar.rede import baixar

URL = "https://trends.google.com/trending?geo=BR&hours=24&hl=pt-BR"
BLOCO = re.compile(r"AF_initDataCallback\(\{key: '[^']+'.*?data:(.*?), sideChannel: \{\}\}\);", re.S)


def ler(html, minimo=50):
    """Lista de [termo, volume, início, crescimento, categorias, relacionados], da maior para a menor."""
    for m in BLOCO.finditer(html):
        try:
            dados = json.loads(m[1])
        except ValueError:
            continue
        lista = next((x for x in dados if isinstance(x, list) and len(x) > 20), None) if isinstance(dados, list) else None
        if lista:
            if len(lista) < minimo:
                raise ValueError(f"o Google mandou só {len(lista)} buscas (mínimo {minimo})")
            v = [[x[0], x[6], x[3][0], x[8], x[10] or [], [r for r in x[9] or [] if r != x[0]]] for x in lista]
            return sorted(v, key=lambda x: -x[1])
    raise ValueError("a página do Google Trends mudou ou bloqueou o acesso: lista não encontrada")


def coletar():
    return ler(baixar(URL))
