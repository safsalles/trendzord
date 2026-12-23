"""Tema e interesses de um assunto, pela categoria do Google ou pela descrição da Wikipédia."""
import re
import unicodedata

GOOGLE = {17: "Esporte", 4: "Entretenimento", 11: "Outros", 10: "Política e governo", 14: "Política e governo", 3: "Economia",
          20: "Clima e desastres", 6: "Jogos e loterias", 9: "Educação e concursos", 7: "Saúde", 1: "Carros", 18: "Tecnologia",
          15: "Ciência", 8: "Lazer", 19: "Viagem", 2: "Beleza", 5: "Comida", 16: "Compras", 13: "Animais"}
ADULTO = "Conteúdo adulto"

# Vale o tema que aparece primeiro na descrição: "empresário, ex-conselheiro do presidente" é Economia
_ADULTO = re.compile(r"porn[oô]|pornogr|hentai|xvideos|xhamster|x video|ato sexual|atos sexuais|relação sexual|sexo (oral|anal|grupal)|parafilia|prostitui|acompanhantes|fatal model|ejacula|masturba|órgão sexual|dupla penetração|kama sutra|erótic|orgasmo|posiç(ão|ões) sexua|práticas? sexua|\bglande\b|\bgenit[aá]|^sexo\b", re.I)
_DESCRICAO = [(t, re.compile(r, re.I)) for t, r in [
    ("Esporte", r"futebol|futebolista|(clube|agremiação|equipe|competição|evento) .{0,12}(esporti|desporti)|poliesportiv|surfe\b|pugilista|torneio|tenista|basquete|automobilis|fórmula 1|piloto|lutador|boxeador|surfista|ginasta|nadador|atleta|treinador|copa do mundo|campeonato|voleibol|olímpic|estádio"),
    ("Entretenimento", r"\b(filmes?|cinema|cineasta|ator|atriz|cantora?|cantores|músic[ao]s?|banda|álbum|canção|single|telenovela|novela|seriado|minissérie|série (de|estadunidense|americana|brasileira|animada|televisiva)|televisão|apresentador|humorista|comediante|influenciador|youtuber|modelo|rapper|dj|compositor|reality|marvel|super-her[óo]i|personage[mn]s?|anime|mangás?|desenho animado|jogos? eletrônicos?|escritor|romance|livro|dupla (sertaneja|musical)|dançarin|jornalista|pintora?\b|escultor|artista|poeta|fotógraf|estilista|tradutor|a[c]?triz|intérprete|musicista|realizador|radiodifusão|grupo (feminino|masculino|musical))"),
    ("Crimes", r"assassin|\bcrimes?\b|criminos|traficante|homicídio|familicídio|sequestr|suicídio"),
    ("Jogos e loterias", r"jogo de azar|loteria"),
    ("Política e governo", r"eleiç|parlamento|sindicalista|revolucionári|líder (comunista|indígena)|polític|president[ea]|ministr[oa]|senador|deputad|governador|prefeit|vereador|partido|advogad|juiz|jurista|primeira-dama|constituição|governo|militar brasileiro|diplomata"),
    ("Economia", r"empres[aá]|banco|empresári|economista|moeda|imposto|companhia|multinacional|bilionári"),
    ("Tecnologia", r"software|navegador|site|plataforma|aplicativo|rede social|inteligência artificial|programa de computador|linguagem de programação|sistema operacional|serviço de|biblioteca digital|extensão"),
    ("Religião", r"papa|arcebispo|bispo|cardeal|santo|santa|religi|igreja|teólogo|bíblic|bíblia|padre|orix|deus|deusa"),
    ("Saúde", r"doença|síndrome|medicamento|transtorno|vírus|infecç|fármaco|médic"),
    ("História", r"faraó|desastre|imperador|imperatriz|rei d|rainha|guerra|batalha|ditador|revolução|império|nazis|histori|príncipe|princesa|cangaceir|golpe|monarca|nobre"),
    ("Mundo", r"país|cidade|capital|município|estado d|unidade federativa|bairro|continente|região|ilha|território|república|província"),
    ("Datas", r"^data$|dia do ano|feriado|celebra|festa|mês|ano d"),
    ("Ciência", r"planeta|espécie|animal|físic|químic|matemátic|biolog|astronom|elemento|cientista|inventor|teoria|letra d|filósof|gênero de|família de"),
]]

# Outros esportes: servem para não chamar tudo de futebol
_OUTRO_ESPORTE = re.compile(r"\b(bucks|raptors|warriors|timberwolves|lakers|nuggets|mavericks|pacers|thunder|pistons|wizards|hornets|76ers|heat|bulls|celtics|clippers|pelicans|hawks|rockets|cavaliers|jazz|grizzlies|suns|trail blazers|nets|knicks|kings|magic|spurs|nba|nbb|nfl|chiefs|patriots|bills|rams|cowboys|seahawks|vikings|chargers|49ers|steelers|packers|raiders|broncos|panthers|giants|buccaneers|cardinals|texans|commanders|titans|mlb|okc|usc|basquete\w*|flabasquete|paulistano|bauru|unifacisa|mogi|v[oô]lei|voleibol|superliga|e-?sports|mibr|surf\w*|poker|boxe\w*|fight\w*|tenista|t[eê]nis|automobilis\w*|f[oó]rmula 1|f1|pilot[oa]|lutador\w*|ufc|mma|gin[aá]stic\w*|ginasta|nadador\w*|nata[cç][aã]o|ciclis\w*|atletismo|fisiculturis\w*)\b", re.I)
_FUTEBOL = re.compile(r"futebol|clube (multi|poli)?(esportivo|desportivo)|(agremiação|associação|clube) (poli|multi)?(esportiva|desportiva)", re.I)
_INTERESSES = [(i, re.compile(r, re.I)) for i, r in [
    ("Vasco", r"\bvasco\b(?! (de quiroga|gonçalves))|netvasco|são januário"),
    ("Botafogo", r"\bbotafogo\b(?!.{0,3}(sp|pb)\b)|fogãonet"),
    ("Análise de dados e IA", r"\b(openai|chatgpt|gemini|nvidia|claude|anthropic|deepseek|copilot|grok|ibge|datafolha|quaest|atlasintel|power bi|excel|python|ipca\S*)\b|inteligência artificial|ciência de dados|estatístic|banco de dados|aprendizado de máquina|sam altman"),
    ("Animes e mangás", r"\b(animes?|mang[áa]s?|mangak[áa])\b"),
    ("Artes visuais", r"\b(pintura|museu|artes (plásticas|visuais)|arquitetura|gravura)\b"),
    ("Design", r"\b(design|tipografia|figma|canva)\b"),
    ("Filmes", r"\b(filmes?|cinema|cinematográfic\w*|trilogia)\b"),
    ("Jogos", r"jogos? eletrônicos?|\b(videogames?|gta|playstation|xbox|nintendo|steam|roblox|fortnite|minecraft)\b"),
    ("Livros", r"\b(livros?|romance de|obra literária|shadow libraries|biblioteca digital|z-library|anna.?s? archive)\b"),
    ("Séries", r"série (de televisão|de tv|televisiva|de streaming|animada)|seriado|sitcom|\bminissérie\b"),
]]
# Profissões só contam no começo da descrição: "cantora, compositora, escritora" não é assunto de livro
_PROFISSOES = [(i, re.compile(r"^.{0,6}\b(" + r + r")", re.I)) for i, r in [
    ("Artes visuais", r"pintora?|escultora?|artista (plástic|visual)|arquitet[oa]|fotógraf[oa]"),
    ("Design", r"designer|tipógraf[oa]"),
    ("Filmes", r"ator|a[c]?triz|cineasta|diretora? de cinema|realizadora?"),
    ("Livros", r"escritora?|poeta|poetisa|romancista|romance|livro"),
]]
INTERESSES = ["Futebol"] + [i for i, _ in _INTERESSES]

# Palavras soltas que não dizem qual é a notícia: ficam na base, mas não aparecem na página
VAGO = set("""igreja;lancha;árvore;muro;casa;estátua;juiz;pagamento;vida útil;praia;parto;condenado;ministro;trabalho;galinha;casamento;
motorista;pegadinha;débito;energia elétrica;água;polícia;educação;graduação;pulmão;galho;guaxinim;urso polar;ferias;férias;recesso;liquidação;
devedor;justiça;churrasqueira;vizinho;passageiro;acidente;clube;minissérie;série de televisão;suspense;ficção científica;jogo eletrônico;
exposição;espetáculo;drama;médico;test;stop;das;projeto;perfil;casal;cidade;negócios;criança;idoso;fogo;explosão;ação;limpeza;rosa;lago;
cavalo;furto;roubo;receita;mercado;franquia;doação;riqueza;prejuízo;rodovia;instituto;baleia;animal;neve;flash;chineses;estacionamento;s;u;k;
h;b;q;2026;2027;patrocinador;artilheiro;ultrapassagem;demolição;atropelamento;navio;raio;fontes;porteiro;condomínio;herança;segurança;estádio;
manifestação;cachoeira;fábrica;auditoria;viatura;cachorro;adoção;litoral;mulher;homem;morte;jogo;ilha;dinheiro;advogado;treinador;governo;
hospital;escola;carro;moto;ônibus;avião;chuva;filme;música;festa;família;filho;filha;mãe;pai;bebê;prefeito;prefeitura;preso;prisão;tiro;
incêndio;loja;presente;salário;aluguel;banco;estrada;ponte;rio;mar;sol;lua;gato;peixe;comida;bolo;carne;natureza;viagem;hotel;piscina""".replace("\n", "").split(";"))


# Subtemas de cada grupo, na ordem que define o tom da cor. Os interesses são subtemas como os outros, e abrem divididos em partes
SUBTEMAS = {
    "Entretenimento": ["Música", "TV e novelas", "Famosos e outros"],
    "Artes": ["Filmes", "Séries", "Livros", "Jogos", "Animes e mangás", "Design", "Artes visuais"],
    "Esporte": ["Jogos e clubes", "Jogadores e técnicos", "Lutas", "Basquete", "Automobilismo", "Vasco", "Botafogo", "Outros esportes"],
    "Política e economia": ["Política", "Economia", "Países e cidades", "Análise de dados e IA"],
    "Dia a dia": ["Datas e religião", "Crimes", "Saúde e ciência", "Tecnologia", "História", "Vida prática", ADULTO, "Outros assuntos"],
}
GRUPO_DE = {s: g for g, v in SUBTEMAS.items() for s in v}
_DO_TEMA = {"Política e governo": "Política", "Economia": "Economia", "Mundo": "Países e cidades", "Datas": "Datas e religião", "Religião": "Datas e religião",
            "Crimes": "Crimes", "Saúde": "Saúde e ciência", "Ciência": "Saúde e ciência", "Animais": "Saúde e ciência", "Clima e desastres": "Saúde e ciência",
            "Tecnologia": "Tecnologia", "História": "História", ADULTO: ADULTO,
            **dict.fromkeys(["Jogos e loterias", "Educação e concursos", "Carros", "Lazer", "Viagem", "Beleza", "Comida", "Compras"], "Vida prática")}
# Vale o que aparece primeiro na descrição: "ator e cantor" fica com os atores
_ENTRETENIMENTO = [(s, re.compile(r, re.I)) for s, r in [
    ("Animes e mangás", r"\banimes?\b|\bmang[áa]s?\b|\bmangak[áa]\b"),
    ("Jogos", r"jogos? eletrônicos?|videogames?"),
    ("Filmes", r"\b(filmes?|cinema\w*|cineasta|a[c]?tor|a[c]?triz|dublador\w*|marvel|dc comics|super-her[óo]i|artes cênicas)\b"),
    ("TV e novelas", r"\b(telenovelas?|novela|seriado|minissérie|série(?! de (jogos|livros|filmes))|televisão|tv|apresentadora?|jornalista|humorista|comediante|reality|radiodifusão)\b"),
    ("Música", r"\b(cantora?|cantores|músic\w*|musical|musicista|banda|álbum|canção|single|rapper|dj|compositora?|dupla|grupo (feminino|masculino)|guitarrista|baterista)\b"),
    ("Livros", r"\b(escritora?|poeta|poetisa|romance|romancista|livros?|dramaturg[oa]|literári[oa])\b"),
]]
_BASQUETE = re.compile(r"\b(okc|nba|nbb|basquete\w*|basquetebol\w*|bucks|raptors|warriors|timberwolves|lakers|nuggets|mavericks|pacers|thunder|pistons|wizards|hornets|76ers|heat|bulls|celtics|clippers|pelicans|hawks|rockets|cavaliers|jazz|grizzlies|suns|trail blazers|nets|knicks|kings|magic|spurs)\b", re.I)
_LUTA = re.compile(r"\b(lutador\w*|ufc|mma|boxe\w*|pugilista|artes marciais|jiu-jitsu|kickbox\w*)\b", re.I)
_MOTOR = re.compile(r"\b(automobilis\w*|f[oó]rmula 1|f1|motogp|motociclis\w*)\b", re.I)
_PARTIDA = re.compile(r"\bx\b|\bcopa\b|supercopa|campeonato|\bliga\b|brasileir[aã]o|libertadores|\bclubes?\b|\bclub\b|futebol clube|agremiação|competição|divisão|torneio|seleção|estádio|tabela|classificação", re.I)
_JOGADOR = re.compile(r"futebolista|jogadora?\b|treinadora?\b|goleir[oa]|atacante|zagueir[oa]|técnic[oa]|árbitr[oa]", re.I)


# partes feitas de gente: um político que também escreveu livro continua em política
_GENTE = {"Autores", "Autores e filmes", "Artistas", "Designers", "Atores e diretores"}
_FORTES = {"Esporte", "Política e governo", "Economia", "Mundo", "Crimes", "Religião", "História"}  # temas que a descrição já resolve


def subtema(tema, nome, descricao="", interesses=(), marca=None):
    """Onde o assunto fica. `marca` é {interesse: parte}, das categorias da Wikipédia, e vale mais que a descrição."""
    marca = marca or {}
    if tema == ADULTO:
        return ADULTO
    for time in ("Vasco", "Botafogo"):  # quem só passou pelo clube continua entre os jogadores, e aparece ao abrir o clube
        if time in interesses and marca.get(time) not in ("Ex-jogadores", "Técnicos"):
            return time
    if tema != "Esporte":
        for i in SUBTEMAS["Artes"] + ["Análise de dados e IA"]:
            if i in marca and not (marca[i] in _GENTE and (tema in _FORTES or tema == "Entretenimento")):
                return i
        if "Análise de dados e IA" in interesses:
            return "Análise de dados e IA"
    if tema == "Entretenimento":
        for texto in (descricao, nome):
            achados = [(x.start(), i, s) for i, (s, r) in enumerate(_ENTRETENIMENTO) if (x := r.search(texto))]
            if achados:
                s = min(achados)[2]
                return "Séries" if s == "TV e novelas" and "Séries" in interesses else s
    if tema == "Entretenimento" or tema not in _FORTES:
        s = next((i for i in SUBTEMAS["Artes"] if i in interesses), None)
        if s:
            return s
    if tema == "Entretenimento":
        return "Famosos e outros"
    if tema == "Esporte":
        texto = f"{nome} | {descricao}"
        if "Futebol" not in interesses:
            return next((s for s, r in (("Lutas", _LUTA), ("Basquete", _BASQUETE), ("Automobilismo", _MOTOR)) if r.search(texto)), "Outros esportes")
        if re.search(r"\bx\b", nome):  # partida cuja página principal é a de um jogador
            return "Jogos e clubes"
        # busca solta sem descrição costuma ser nome de jogador
        return "Jogadores e técnicos" if _JOGADOR.search(descricao) or not _PARTIDA.search(texto) else "Jogos e clubes"
    return _DO_TEMA.get(tema, "Outros assuntos")


def norm(s):
    """Texto para comparar: sem acento, sem maiúscula e sem o complemento entre parênteses."""
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s)
    s = "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def da_wikipedia(titulo, descricao):
    if _ADULTO.search(f"{titulo} {descricao}"):
        return ADULTO
    if not descricao:  # o complemento do título também diz o que é: "XXX (série de filmes)"
        descricao = (re.search(r"\(([^)]+)\)\s*$", titulo) or ("", ""))[1]
    if not descricao:
        return "Sem tema"
    if re.search(r"ficção|jogos? eletrônicos?|personage", descricao, re.I):
        return "Entretenimento"
    for texto in (descricao, titulo):
        achados = [(x.start(), i, t) for i, (t, r) in enumerate(_DESCRICAO) if (x := r.search(texto))]
        if achados:
            return min(achados)[2]
    return "Outros"


def profissao(interesse, descricao):
    return any(i == interesse and r.search(descricao) for i, r in _PROFISSOES)


def interesses(nome, tema, descricao="", termos=()):
    if tema == ADULTO:
        return []
    texto = " | ".join([nome, descricao, *termos])
    futebol = bool(_FUTEBOL.search(descricao))
    achou = [i for i, r in _INTERESSES if r.search(texto)]
    achou += [i for i, r in _PROFISSOES if i not in achou and r.search(descricao)]
    if descricao and not futebol:  # "Vasco" também é nome de gente
        achou = [i for i in achou if i not in ("Vasco", "Botafogo")]
    if futebol or (tema == "Esporte" and not _OUTRO_ESPORTE.search(f"{nome} {descricao}")):
        achou.insert(0, "Futebol")
    return achou
