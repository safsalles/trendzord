# Trendzord

*Read in: [Português](README.md)*

[![Tests](https://github.com/safsalles/trendzord/actions/workflows/testes.yml/badge.svg)](https://github.com/safsalles/trendzord/actions/workflows/testes.yml)

**What is Brazil talking about today, and is that a lot or a little compared with a normal day?** Trendzord combines trending Google searches and the most read pages on Portuguese Wikipedia into a single measure, and shows it all in a bubble map that updates itself every day.

**[Open the dashboard](https://safsalles.github.io/trendzord/)** (in Portuguese)

![Map of the day's topics: each bubble is a topic and the color is its theme](docs/painel.png)

Clicking a theme brings in more topics and splits the map into subthemes, in shades of the same color:

![Entertainment split into movies, music, TV, books and games](docs/subtemas.png)

## How to read it

- **100 points = the leader of a typical day.** On Google, that equals 200,000 searches; on Wikipedia, 19,338 views. There is no ceiling: a very strong topic goes above 100, so one day can be compared with another.
- **Week** is the daily average over the last 7 days. A day when the topic did not show up counts as zero.
- **"x o normal"** (times the normal level) compares the last day's views with the page's own 60-day median.
- Terms and pages about the same topic become a single bubble. The biggest search and the most read page count, and the points from the two sources are added.

## Limitations

- Google only reports the lower bound of a search range ("more than 100 thousand"), not the exact number.
- The two scale values came from a sample of days in 2026 and are fixed in `radar/regua.py`. They will be recalculated once the dataset has 30 days.
- The dataset started on 23/12/2026 (day/month). Until it has 7 days, Week uses the days available and says how many there are.
- Themes and subthemes come from automatic rules, based on the Wikipedia description or the Google category, and are sometimes wrong.

## YouTube, kept separate

The dashboard also has a YouTube-only page, with the videos trending right now and their original view counts. The API rules do not allow mixing these numbers with other sources, creating a score or storing them for more than 30 days. So YouTube adds no points and is not stored in the dataset; on the main map, the ▶ sign only tells you the topic is trending there too.

## How it works

```
GitHub Actions, twice a night
  coletar.py  ->  base/YYYY-MM-DD.json   original numbers from each source
  montar.py   ->  saida/                 one page per day, published on GitHub Pages
```

| File | What it does |
| --- | --- |
| `coletar.py` | Completes the day's file. Safe to run again: it only fetches what is missing |
| `montar.py` | Rebuilds every page from the dataset |
| `radar/` | Sources, scale, themes and day-to-day comparison |
| `assuntos/` | Daily review: name, merged terms and reason with a link. Without it, fixed rules apply |
| `modelo*.html`, `mapa.js`, `estilo.css` | The page, with no external library |

To run it on your computer (plain Python, nothing to install; `pytest` for the tests):

```
py coletar.py
py montar.py
py -m pytest
```

The `YOUTUBE_API_KEY` is optional: without it, the YouTube page and the ▶ sign do not appear.

## Sources

Google Trends (https://www.google.com/trends), Wikimedia Pageviews, Portuguese Wikipedia, Wikidata and YouTube.
