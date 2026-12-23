"""Acesso à internet, igual para todas as fontes."""
import time
import urllib.error
import urllib.request

AGENTE = {"User-Agent": "trend-radar/0.1 (personal research)"}


def baixar(url, cabecalhos=None):
    """Baixa um texto. Em caso de 429, espera o que o servidor pede (até 20 s) e tenta só mais uma vez."""
    for vez in (1, 2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={**AGENTE, **(cabecalhos or {})}), timeout=30) as r:
                return r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code != 429 or vez == 2:
                raise
            espera = e.headers.get("retry-after") or ""
            time.sleep(min(int(espera) if espera.isdigit() else 5, 20) + 1)
