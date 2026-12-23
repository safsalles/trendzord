# Trendzord

*Leia em: [English](README.en.md)*

[![Testes](https://github.com/safsalles/trendzord/actions/workflows/testes.yml/badge.svg)](https://github.com/safsalles/trendzord/actions/workflows/testes.yml)

**Do que o Brasil está falando hoje, e isso é muito ou pouco perto de um dia normal?** O Trendzord junta as buscas em alta no Google e as páginas mais lidas da Wikipédia em português numa medida só, e mostra tudo num mapa de bolas que se atualiza sozinho todo dia.

**[Abrir o painel](https://safsalles.github.io/trendzord/)**

![Mapa com os assuntos do dia: cada bola é um assunto e a cor é o tema](docs/painel.png)

Clicar num tema traz mais assuntos e divide o mapa em subtemas, em tons da mesma cor:

![Artes dividida em filmes, séries, livros, jogos, animes, design e artes visuais](docs/subtemas.png)

**Em alta** troca a medida: o tamanho passa a ser quantas vezes o assunto superou o normal dele.

![Mapa dos assuntos em alta, do que mais passou do normal para o que menos passou](docs/em_alta.png)

## Como ler

- **100 pontos = o líder de um dia típico.** No Google, isso equivale a 200.000 buscas; na Wikipédia, a 19.338 acessos. Não há teto: um assunto muito forte passa de 100, e por isso um dia pode ser comparado com outro.
- **Semana** é a média por dia dos últimos 7 dias. Um dia em que o assunto não apareceu conta zero.
- **Em alta** separa o que é sempre lido do que está crescendo agora. O tamanho da bola é quantas vezes o assunto passou do normal dele, e só entra quem está em pelo menos 2x.
- **"x o normal"** usa a mesma régua para as duas fontes. Na Wikipédia, o normal é a mediana de 60 dias da página. No Google, sai do crescimento que ele informa, que vai até 1.000% (11x).
- **Interesses** ficam dentro das categorias: Vasco e Botafogo em Esporte; análise de dados e IA em Política e economia; filmes, séries, livros, jogos, animes, design e artes visuais em Artes. Ao abrir, cada um se divide em partes. No Vasco: elenco, ex-jogadores, técnicos, clube e jogos. Quem pertence a cada parte vem das categorias da Wikipédia, e entram também páginas que não estão entre as mais lidas do dia.
- Termos e páginas do mesmo assunto viram uma bola só. Contam a maior busca e a página mais lida, e os pontos das duas fontes se somam.

## Ideias de post

A aba **Ideias** transforma os assuntos que passaram do normal em pauta para duas áreas, design gráfico e análise de dados: o que postar, como fazer, em que formato e onde achar o material.

![Lista de ideias de post para design gráfico, cada uma ligada a um assunto do dia](docs/ideias.png)

São regras fixas, sem inteligência artificial, em `radar/ideias.py`. O tipo do assunto (filme, marca, imposto, partida, data comemorativa e outros) define o ângulo. Entram até 10 por área, no máximo 2 do mesmo tipo e nunca a mesma ideia duas vezes no dia. Mortes, crimes, doenças e intimidade ficam de fora das ideias quando o nome, a descrição ou os termos do Google permitem reconhecer.

Ao lado ficam duas listas, com até 12 assuntos cada: os que mais passaram do normal hoje, contando também o tamanho, e os de maior média de pontos na semana. Assim, o que as regras não reconhecem também aparece.

## Limites

- O Google só informa a faixa mínima de buscas ("mais de 100 mil"), não o número exato.
- Às vezes a busca em alta é uma palavra solta, como "débito", e o Google não diz a qual notícia ela se refere. As mais comuns estão numa lista em `radar/temas.py`: ficam guardadas na base, mas não aparecem na página, a menos que a revisão do dia dê nome ao assunto.
- Os dois valores da régua saíram de uma amostra de dias de 2026 e estão fixos em `radar/regua.py`. Serão recalculados quando a base tiver 30 dias.
- A base começou em 23/12/2026. Até completar 7 dias, a Semana usa os que tem e diz quantos são.
- Um assunto cujo normal fica abaixo de 100 acessos na Wikipédia (ou o equivalente, cerca de 1.000 buscas) é comparado com esse piso, para algo pequeno não parecer explosão. Por isso uma busca pequena com alta de 1.000% aparece com menos de 11x.
- Tema e subtema saem de regras automáticas, pela descrição da Wikipédia ou pela categoria do Google, e erram em alguns casos.

## YouTube, à parte

O painel também tem uma página só do YouTube, com os vídeos em alta no momento e as visualizações originais. As regras da API não deixam misturar esses números com os de outras fontes, criar nota nem guardar por mais de 30 dias. Por isso ele não soma pontos e não entra na base; no mapa principal, o sinal ▶ só avisa que o assunto também está em alta lá.

Ela usa as mesmas categorias do painel. Música abre por gênero e Jogos por jogo. A lista em alta que o YouTube fornece é de música, filmes e jogos, por isso Esporte e Política e economia costumam ficar sem vídeo, e categoria sem vídeo não aparece.

## Como funciona

```
GitHub Actions, duas vezes por madrugada
  coletar.py           ->  base/AAAA-MM-DD.json   números originais de cada fonte
  coletar.py universo  ->  o mesmo arquivo        páginas ligadas aos interesses
  montar.py            ->  saida/                 uma página por dia, publicada no GitHub Pages
```

| Arquivo | O que faz |
| --- | --- |
| `coletar.py` | Completa o arquivo do dia. Pode rodar de novo: só busca o que falta |
| `montar.py` | Refaz todas as páginas a partir da base |
| `radar/` | Fontes, régua, temas, universo dos interesses e comparação entre os dias |
| `assuntos/` | Revisão do dia: nome, junção de termos e motivo com link. Sem ela, valem as regras fixas |
| `modelo*.html`, `mapa.js`, `estilo.css` | A página, sem biblioteca externa |

Para rodar no seu computador (só Python, sem instalar nada; `pytest` para os testes):

```
py coletar.py
py coletar.py universo
py montar.py
py -m pytest
```

A chave `YOUTUBE_API_KEY` é opcional: sem ela, a página do YouTube e o sinal ▶ não aparecem.

## Fontes

Google Trends (https://www.google.com/trends), Wikimedia Pageviews, Wikipédia em português, Wikidata e YouTube.
