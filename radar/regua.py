"""A medida única: 100 pontos = o líder de um dia típico em cada fonte. Não tem teto e não muda de um dia para o outro."""
GOOGLE = 200_000  # buscas: mediana dos líderes de 16 a 22/12/2026. Recalcular quando a base tiver 30 dias
WIKIPEDIA = 19_338  # acessos: mediana dos líderes de 32 dias espalhados em um ano


def pontos(buscas=0, acessos=0):
    """Pontos por fonte: {"g": Google, "w": Wikipédia}. Só entra a fonte que tem número."""
    p = {}
    if buscas:
        p["g"] = 100 * buscas / GOOGLE
    if acessos:
        p["w"] = 100 * acessos / WIKIPEDIA
    return p
