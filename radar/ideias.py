"""Ideias de post por profissão, só com regras: o tipo do assunto decide o ângulo, o formato e onde achar o material."""
import math
import re
from urllib.parse import quote

PERFIS = {"design": "Design gráfico", "dados": "Análise de dados"}
INSTA, LINKED, PDF = "Instagram, carrossel", "LinkedIn, texto com imagem", "LinkedIn, documento em páginas"
_img = lambda antes="", depois="": lambda q: "https://www.google.com/search?udm=2&q=" + quote(f"{antes}{q}{depois}")
_BEHANCE = lambda q: "https://www.behance.net/search/projects?search=" + quote(q)
_TRENDS = lambda q: "https://trends.google.com.br/trends/explore?geo=BR&q=" + quote(q)
_fixo = lambda u: lambda q: u

# Não vira ideia: morte, crime, doença e intimidade de alguém
_FORA = re.compile(r"\b(mort[eoa]s?|morr(e|eu|em|eram|er|endo)|falec\w+|velório|enterro|funeral|luto|câncer|tumor|doenças?|doente|internad[oa]|internação|uti|avc|infarto|cirurgia|"
                   r"acidentes?|tragédia|crimes?|criminos\w+|pres[oa]s?|prisão|detid[oa]|homicídio|feminicídio|suicídio|assassin\w*|estupr\w*|abuso|agress\w+|agredi\w+|"
                   r"tiroteio|balead[oa]|esfaquead[oa]|sequestr\w*|golpe|fraude|terroris\w*|nazis\w*|"
                   r"íntim[oa]s?|intim[oa]s?|nudes?|nudez|pelad[oa]|sexua(l|is)|sexo|vazad[oa]s?|vazamento|traição|polêmica)\b|[–-]202[67]\)", re.I)

# (tipo, subtemas em que vale ou None, o que o nome ou a descrição precisa ter, {perfil: (força de 1 a 3, [(ideia, como fazer, formato, nome do link, link)])})
TIPOS = [
    ("imposto", None, r"\b(ipva|iptu|imposto de renda)\b", {
        "design": (3, [("Refaça o calendário de pagamento para ler no celular", "Mostre o oficial e a sua versão lado a lado e explique 3 escolhas: ordem, contraste e tamanho da letra.", PDF, "Ver o calendário oficial", _img("calendário "))]),
        "dados": (3, [("Pagar à vista ou deixar o dinheiro rendendo?", "Compare o desconto com o rendimento do mesmo dinheiro até a última parcela. Um gráfico com as duas linhas resolve.", LINKED, "Taxas no Banco Central", _fixo("https://www3.bcb.gov.br/sgspub/"))])}),
    ("benefício", None, r"\b(bolsa família|fgts|abono|pis|salário mínimo|décimo terceiro|13º|inss)\b", {
        "design": (3, [("Explique o benefício em 4 telas", "Uma pergunta por tela: quem recebe, quanto, quando e onde consultar. O post é sobre deixar informação pública clara.", PDF, "Ver como é hoje", _img("calendário "))]),
        "dados": (3, [("Mostre no mapa quem recebe, por município", "Divida pelo número de habitantes: só o total mostra onde mora mais gente.", LINKED, "Portal da Transparência", _fixo("https://portaldatransparencia.gov.br/download-de-dados"))])}),
    ("indicador", None, r"\b(ipca\S*|inflação|selic|dólar|pib|desemprego)\b", {
        "design": (2, [("Transforme o número do dia em um card que se entende em 3 segundos", "Um número, uma comparação e uma frase. Mostre a versão poluída e a limpa.", INSTA, "Ver exemplos", _BEHANCE)]),
        "dados": (3, [("Mostre o que mais pesou no número", "Abra o resultado por grupo e ordene. O total todo mundo já noticiou.", LINKED, "Tabelas do IBGE", _fixo("https://sidra.ibge.gov.br"))])}),
    ("loteria", None, r"\b(loto\w+|mega.?sena|quina|loteria|jogo de azar)\b", {
        "dados": (3, [("Calcule a chance real de ganhar", "Compare com algo do dia a dia e mostre quanto se gasta, em média, até o primeiro prêmio.", INSTA, "Interesse ao longo do tempo", _TRENDS)])}),
    ("clima", None, r"\b(onda de calor|frente fria|temperatura|temporal|ciclone)\b", {
        "design": (2, [("Redesenhe o aviso de tempo", "Um card em que a pessoa entende o risco e o que fazer sem ler o texto todo.", INSTA, "Ver avisos atuais", _img("aviso meteorológico "))]),
        "dados": (3, [("Compare a temperatura de hoje com a média dos últimos anos", "Uma linha clara para cada ano e o atual em destaque.", LINKED, "Dados do Inmet", _fixo("https://bdmep.inmet.gov.br"))])}),
    ("data", ["Datas e religião", "Vida prática"], r"\b(natal|ano novo|réveillon|páscoa|carnaval|dia d[aoe]s? \D+|festa junina|black friday)\b", {
        "design": (3, [("Monte 3 paletas da data que fujam do óbvio", "Mostre cada uma aplicada na mesma peça, para a pessoa ver a diferença que a cor faz.", INSTA, "Referências no Behance", _BEHANCE),
                       ("Mostre uma arte da data do rascunho ao final", "Quatro quadros: ideia, rascunho, teste de cor e peça pronta.", INSTA, "Referências no Behance", _BEHANCE)]),
        "dados": (3, [("Em que dia as pessoas começam a procurar?", "Sobreponha os últimos 5 anos e marque quando a busca sobe. Serve para quem planeja campanha.", INSTA, "Buscas ano a ano", _TRENDS)])}),
    ("filme que vai estrear", ["Filmes"], r"^futuro filme", {
        "design": (3, [("Crie o cartaz antes do oficial", "Use só o que já se sabe da história e explique cada escolha. Quando o oficial sair, você tem o segundo post.", INSTA, "Ver os cartazes da série", _img("cartaz "))]),
        "dados": (2, [("Quanto cada filme da série rendeu?", "Uma barra por filme, em ordem de estreia, corrigida pela inflação. O leitor vê sozinho o que esperar do próximo.", LINKED, "Bilheterias", _fixo("https://www.boxofficemojo.com"))])}),
    ("filme", ["Filmes"], r"^filme de|\bfranquia\b", {
        "design": (3, [("Explique o cartaz em 3 pontos", "Marque em cima da imagem: para onde o olho vai primeiro, que cor manda e como a letra ajuda.", INSTA, "Ver os cartazes", _img("cartaz ")),
                       ("Compare os cartazes da série de filmes lado a lado", "Escolha 3 ou 4 e mostre o que mudou em cor, letra e composição.", INSTA, "Ver os cartazes", _img("cartaz "))]),
        "dados": (3, [("Ponha a bilheteria no tamanho certo", "Compare com filmes parecidos e corrija pela inflação: o recorde continua de pé?", LINKED, "Bilheterias", _fixo("https://www.boxofficemojo.com")),
                      ("Nota alta é o mesmo que muito público?", "Cruze nota e número de votos dos filmes da mesma série em um gráfico de pontos.", LINKED, "Dados abertos do IMDb", _fixo("https://developer.imdb.com/non-commercial-datasets/"))])}),
    ("personagem", None, r"\bpersonagem\b|\bsuper-her[óo]i\b", {
        "design": (3, [("Conte a evolução do símbolo em uma linha do tempo", "Cinco versões bastam. Em cada uma, diga o que ficou mais simples.", INSTA, "Ver as versões", _img("evolução logo "))])}),
    ("série", ["Séries"], r"série", {
        "design": (2, [("Analise a abertura ou o cartaz da série", "Que letra e que cores dizem o gênero antes de qualquer cena?", INSTA, "Ver os cartazes", _img("cartaz série "))]),
        "dados": (2, [("Faça o mapa de calor das notas por episódio", "Temporada na linha, episódio na coluna. Dá para ver onde a série caiu.", LINKED, "Dados abertos do IMDb", _fixo("https://developer.imdb.com/non-commercial-datasets/"))])}),
    ("jogo eletrônico", ["Jogos"], r"", {
        "design": (3, [("Redesenhe um menu do jogo", "Mostre a tela original, a sua e o que ficou mais fácil de achar.", INSTA, "Ver as telas", _img("", " menu interface"))]),
        "dados": (2, [("Mostre a vida do jogo em um gráfico", "Buscas mês a mês, com lançamento e atualizações marcados.", LINKED, "Buscas ao longo do tempo", _TRENDS)])}),
    ("música", ["Música"], r"^(cantora?|banda|dupla|rapper|grupo (musical|feminino|masculino)|músic[oa])\b", {
        "design": (2, [("Compare as capas dos discos", "Coloque em ordem e mostre como letra, foto e cor acompanham cada fase.", INSTA, "Ver as capas", _img("capas dos álbuns ")),
                       ("Crie o cartaz de um show com uma cor e uma letra só", "A limitação é o assunto do post: conte o que precisou cortar.", INSTA, "Referências no Behance", _img("cartaz show "))]),
        "dados": (2, [("O assunto virou audição?", "Veja se as músicas subiram nas paradas depois da notícia. Marque o dia no gráfico.", LINKED, "Paradas do Spotify", _fixo("https://charts.spotify.com"))])}),
    ("arte", ["Artes visuais"], r"\b(pintora?|artista|escultora?|arquitet[oa]|quadro|fotógraf[oa])\b", {
        "design": (3, [("O que esse artista ensina para quem faz layout", "Pegue uma obra e mostre a composição com linhas por cima. Depois aplique em uma peça sua.", INSTA, "Ver as obras", _img("obras "))])}),
    ("livro", ["Livros"], r"\b(romance|livro|escritora?|poeta)\b", {
        "design": (2, [("Redesenhe a capa de um livro", "Mostre a capa atual, três caminhos e o escolhido, com o motivo.", INSTA, "Ver as capas", _img("capas livros "))])}),
    ("basquete", ["Basquete"], r" x ", {
        "design": (1, [("Faça a arte do placar em duas versões", "Uma só com letra, outra com foto. Pergunte qual funciona melhor.", INSTA, "Ver exemplos", _img("arte placar "))]),
        "dados": (2, [("Mostre de onde saíram os pontos", "Compare os times por tipo de arremesso: garrafão, meia distância e três.", LINKED, "Estatísticas da NBA", _fixo("https://www.basketball-reference.com"))])}),
    ("partida", ["Jogos e clubes", "Vasco", "Botafogo"], r" x ", {
        "design": (2, [("Faça a arte do placar em duas versões", "Uma só com letra, outra com foto. Pergunte qual funciona melhor.", INSTA, "Ver exemplos", _img("arte placar ")),
                       ("Compare os escudos dos dois times", "Forma, número de cores e leitura em tamanho pequeno. Qual funciona como ícone de aplicativo?", INSTA, "Ver os escudos", _img("escudos "))]),
        "dados": (3, [("Conte o jogo em um gráfico só", "Finalizações acumuladas por minuto, uma linha para cada time, com os gols marcados.", LINKED, "Estatísticas do jogo", _fixo("https://fbref.com")),
                      ("O favorito ganhou?", "Compare o valor de mercado dos elencos com o resultado e com os últimos confrontos.", LINKED, "Valor dos elencos", _fixo("https://www.transfermarkt.com.br"))])}),
    ("campeonato", None, r"\b(campeonato|liga|brasileirão|libertadores)\b", {
        "design": (2, [("Redesenhe a tabela do campeonato para o celular", "Decida o que sai da tela e mostre por que ficou mais rápido de ler.", INSTA, "Ver as tabelas", _img("tabela "))]),
        "dados": (2, [("Dinheiro compra posição?", "Cruze valor do elenco e pontos. Os times longe da linha são a história do post.", LINKED, "Valor dos elencos", _fixo("https://www.transfermarkt.com.br"))])}),
    ("luta", ["Lutas"], r"", {
        "dados": (1, [("Como esse lutador costuma vencer?", "Separe as vitórias por nocaute, finalização e decisão e compare com a categoria.", LINKED, "Estatísticas do UFC", _fixo("http://ufcstats.com"))])}),
    ("jogador", ["Jogadores e técnicos", "Vasco", "Botafogo"], r"^futebolista", {
        "dados": (2, [("Mostre a carreira em gols e jogos por temporada", "Uma barra por temporada, na cor do clube. O auge aparece sozinho.", LINKED, "Histórico do jogador", _fixo("https://www.transfermarkt.com.br"))])}),
    ("inteligência artificial", ["Análise de dados e IA"], r"\b(inteligência artificial|chatbot|openai|anthropic|nvidia|chatgpt|claude|gemini|deepseek)\b", {
        "design": (3, [("Teste a ferramenta em uma peça real", "Mostre o que ela fez, o que você corrigiu e quanto tempo levou.", INSTA, "Ver exemplos", _BEHANCE)]),
        "dados": (3, [("Faça a mesma pergunta de dados para 3 ferramentas", "Dê uma planilha pequena com resposta conhecida e mostre quem acertou.", LINKED, "Bases para testar", _fixo("https://huggingface.co/datasets"))])}),
    ("marca", None, r"^(empresa|banco|companhia|multinacional|rede de lojas|marca d[aeo])\b|\((empresa|marca)\)|^caixa econômica\b", {
        "design": (3, [("Conte a evolução do logotipo", "Do primeiro ao atual, com uma frase sobre o que cada mudança resolveu.", PDF, "Ver os logotipos", _img("evolução logotipo ")),
                       ("Como a marca fica sem o logotipo?", "Mostre só cor, letra e forma e pergunte se dá para reconhecer.", INSTA, "Ver a identidade", _img("identidade visual "))]),
        "dados": (2, [("Compare as reclamações com as dos concorrentes", "Use reclamações por cliente e tempo de resposta: só o total pune quem é maior.", LINKED, "Dados do consumidor.gov.br", _fixo("https://www.consumidor.gov.br/pages/dadosabertos/externo/"))])}),
    ("cidade", ["Países e cidades"], r"município brasileiro|cidade brasileira", {
        "design": (1, [("Crie um símbolo para a cidade", "Parta de uma coisa só: um prédio, uma comida ou uma paisagem.", INSTA, "Ver a cidade", _img())]),
        "dados": (2, [("Retrato da cidade em 4 números", "População, renda, escola e trabalho, sempre ao lado da média do estado.", LINKED, "Cidades, do IBGE", _fixo("https://cidades.ibge.gov.br"))])}),
    ("país", ["Países e cidades"], r"\bpaís\b", {
        "dados": (2, [("Compare o país com o Brasil em um gráfico", "Escolha um indicador que ajude a entender a notícia e mostre 20 anos.", LINKED, "Our World in Data", _fixo("https://ourworldindata.org"))])}),
]
TIPOS = [(t, s, re.compile(r, re.I), p) for t, s, r, p in TIPOS]


_PUBLICO = ("imposto", "benefício")  # o Google costuma chamar pelo órgão ("sefaz bahia") e citar o assunto só nos termos relacionados
_SO_NOME = ("partida", "basquete")


def tipo(nome, descricao, sub, ligadas=(), termos=()):
    """(tipo, termo que o revelou) do primeiro que serve, ou None. O motivo da alta às vezes só aparece nos termos do Google."""
    if _FORA.search(" | ".join([nome, descricao, *ligadas, *termos])):
        return None
    for t in TIPOS:
        if t[1] is not None and sub not in t[1]:
            continue
        alvo = [nome] if t[0] in (*_SO_NOME, "campeonato") else [nome, descricao, *(ligadas if t[0] in _PUBLICO else ())]
        achado = next((x for x in alvo if t[2].search(x)), None)
        if achado is not None:
            return t, achado
    return None


def busca(a, t, achado):
    """O que pôr na pesquisa: o jogo, o termo do imposto ou o nome da página da Wikipédia, sem o que atrapalha."""
    if t in _SO_NOME:
        q = next((x for x in a["termos"] if " x " in x), a["nome"])
    elif t in _PUBLICO:
        q = re.sub(r"^(consultar?|calendário( d[oe])?) ", "", achado, flags=re.I)
    else:
        q = (a["paginas"] or [a["nome"]])[0]
    q = re.sub(r"\s*\(.*?\)", "", q)
    return re.sub(r"\s\d{4}$", "", q) if t == "loteria" else q


def peso(fora, pontos):
    """Junta o quanto passou do normal e o tamanho, para nem um assunto minúsculo nem um de todo dia ficar na frente."""
    return (1 + math.log2(min(fora, 32))) * (1 + math.log1p(pontos))


def noticia(q):
    return "https://news.google.com/search?hl=pt-BR&gl=BR&ceid=BR:pt-419&q=" + quote(q)


def ideias(assuntos, perfil, quantas=10, por_tipo=2):
    """As melhores do dia para a profissão. Pesa o quanto o assunto passou do normal, o tamanho e o quanto o tipo rende.

    Cada assunto traz nome, descricao, sub, fora, pontos, termos, paginas e ligadas.
    """
    L = []
    for a in assuntos:
        achou = a["fora"] >= 2 and tipo(a["nome"], a["descricao"], a["sub"], a["ligadas"], a["termos"])
        if achou and perfil in achou[0][3]:
            forca = achou[0][3][perfil][0]
            L.append((forca * peso(a["fora"], a["pontos"]), a, *achou))
    L.sort(key=lambda x: (-x[0], x[1]["nome"]))
    saida, usados, ditas = [], {}, set()
    for _, a, t, achado in L:
        livre = next((o for o in t[3][perfil][1] if o[0] not in ditas), None)  # a mesma ideia nunca aparece duas vezes
        if livre is None or usados.get(t[0], 0) >= por_tipo:
            continue
        ideia, como, formato, fonte, link = livre
        usados[t[0]] = usados.get(t[0], 0) + 1
        ditas.add(ideia)
        q = busca(a, t[0], achado)
        saida.append({"assunto": a, "tipo": t[0], "ideia": ideia, "como": como, "formato": formato, "fonte": fonte, "link": link(q),
                      "noticia": noticia(q)})
        if len(saida) == quantas:
            break
    return saida
