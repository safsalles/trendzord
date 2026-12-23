# Trendzord

*Leia em: [English](README.en.md)*

[![Testes](https://github.com/safsalles/trendzord/actions/workflows/testes.yml/badge.svg)](https://github.com/safsalles/trendzord/actions/workflows/testes.yml)

**Do que o Brasil está falando hoje, e isso é muito ou pouco perto de um dia normal?** O Trendzord junta as buscas em alta no Google e as páginas mais lidas da Wikipédia em português numa medida só, e mostra tudo num mapa de bolas que se atualiza sozinho todo dia.

**[Abrir o painel](https://safsalles.github.io/trendzord/)**

![Mapa com os assuntos do dia: cada bola é um assunto e a cor é o tema](docs/painel.png)

Clicar num tema traz mais assuntos e divide o mapa em subtemas, em tons da mesma cor:

![Entretenimento dividido em filmes, música, TV, livros e jogos](docs/subtemas.png)

## Como ler

- **100 pontos = o líder de um dia típico.** No Google, isso equivale a 200.000 buscas; na Wikipédia, a 19.338 acessos. Não há teto: um assunto muito forte passa de 100, e por isso um dia pode ser comparado com outro.
- **Semana** é a média por dia dos últimos 7 dias. Um dia em que o assunto não apareceu conta zero.
- **"x o normal"** compara os acessos do último dia com a mediana de 60 dias da própria página.
- Termos e páginas do mesmo assunto viram uma bola só. Contam a maior busca e a página mais lida, e os pontos das duas fontes se somam.

## Limites

- O Google só informa a faixa mínima de buscas ("mais de 100 mil"), não o número exato.
- Os dois valores da régua saíram de uma amostra de dias de 2026 e estão fixos em `radar/regua.py`. Serão recalculados quando a base tiver 30 dias.
- A base começou em 23/12/2026. Até completar 7 dias, a Semana usa os que tem e diz quantos são.
- Tema e subtema saem de regras automáticas, pela descrição da Wikipédia ou pela categoria do Google, e erram em alguns casos.

## YouTube, à parte

O painel também tem uma página só do YouTube, com os vídeos em alta no momento e as visualizações originais. As regras da API não deixam misturar esses números com os de outras fontes, criar nota nem guardar por mais de 30 dias. Por isso ele não soma pontos e não entra na base; no mapa principal, o sinal ▶ só avisa que o assunto também está em alta lá.

## Como funciona

```
GitHub Actions, duas vezes por madrugada
  coletar.py  ->  base/AAAA-MM-DD.json   números originais de cada fonte
  montar.py   ->  saida/                 uma página por dia, publicada no GitHub Pages
```

| Arquivo | O que faz |
| --- | --- |
| `coletar.py` | Completa o arquivo do dia. Pode rodar de novo: só busca o que falta |
| `montar.py` | Refaz todas as páginas a partir da base |
| `radar/` | Fontes, régua, temas e comparação entre os dias |
| `assuntos/` | Revisão do dia: nome, junção de termos e motivo com link. Sem ela, valem as regras fixas |
| `modelo*.html`, `mapa.js`, `estilo.css` | A página, sem biblioteca externa |

Para rodar no seu computador (só Python, sem instalar nada; `pytest` para os testes):

```
py coletar.py
py montar.py
py -m pytest
```

A chave `YOUTUBE_API_KEY` é opcional: sem ela, a página do YouTube e o sinal ▶ não aparecem.

## Fontes

Google Trends (https://www.google.com/trends), Wikimedia Pageviews, Wikipédia em português, Wikidata e YouTube.
