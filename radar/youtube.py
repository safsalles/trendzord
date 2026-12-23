"""Vídeos em alta no Brasil, pela interface oficial (música, filmes e jogos).

As regras do YouTube não deixam somar estes números com os de outras fontes, criar nota própria nem guardar por mais
de 30 dias. Por isso nada daqui entra na base: serve só para a página do YouTube, com a lista do momento, e para o sinal ▶.
https://developers.google.com/youtube/terms/developer-policies
"""
import json
import os

from radar.rede import baixar

URL = "https://www.googleapis.com/youtube/v3/videos?part=snippet,statistics,topicDetails&chart=mostPopular&regionCode=BR&maxResults=50"


def coletar():
    """Lista de [id, título, canal, publicado em, categoria, visualizações, comentários, etiquetas, gêneros], na ordem do YouTube.

    None se a chave não foi configurada. A chave vai no cabeçalho para nunca aparecer em endereço ou mensagem de erro.
    """
    chave = os.environ.get("YOUTUBE_API_KEY", "").strip()
    if not chave:
        return None
    videos, pagina = {}, ""
    for _ in range(4):
        r = json.loads(baixar(URL + (f"&pageToken={pagina}" if pagina else ""), {"X-Goog-Api-Key": chave}))
        for v in r.get("items", []):
            s, n = v["snippet"], v.get("statistics", {})
            videos.setdefault(v["id"], [v["id"], s["title"], s["channelTitle"], s["publishedAt"], int(s["categoryId"]),
                                        int(n.get("viewCount", 0)), int(n.get("commentCount", 0)), s.get("tags", [])[:8],
                                        [u.rsplit("/", 1)[-1] for u in v.get("topicDetails", {}).get("topicCategories", [])]])
        pagina = r.get("nextPageToken", "")
        if not pagina:
            break
    if not videos:
        raise ValueError("o YouTube respondeu sem nenhum vídeo")
    return list(videos.values())


if __name__ == "__main__":
    lista = coletar()
    if lista is None:
        raise SystemExit("YOUTUBE_API_KEY não configurada")
    print(f"Chave do YouTube OK: {len(lista)} vídeos")
