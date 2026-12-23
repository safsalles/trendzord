# Trendzord

*Read in: [Português](README.md)*

[![Tests](https://github.com/safsalles/trendzord/actions/workflows/testes.yml/badge.svg)](https://github.com/safsalles/trendzord/actions/workflows/testes.yml)

**What is Brazil talking about today, and is that a lot or a little compared with a normal day?** Trendzord combines trending Google searches and the most read pages on Portuguese Wikipedia into a single measure, and shows it all in a bubble map that updates itself every day.

**[Open the dashboard](https://safsalles.github.io/trendzord/)** (in Portuguese)

![Map of the day's topics: each bubble is a topic and the color is its theme](docs/painel.png)

Clicking a theme brings in more topics and splits the map into subthemes, in shades of the same color:

![Arts split into movies, series, books, games, anime, design and visual arts](docs/subtemas.png)

**Em alta** (rising) changes the measure: size becomes how many times the topic exceeded its own normal level.

![Map of rising topics, sized by how far each one is above its normal level](docs/em_alta.png)

## How to read it

- **100 points = the leader of a typical day.** On Google, that equals 200,000 searches; on Wikipedia, 19,338 views. There is no ceiling: a very strong topic goes above 100, so one day can be compared with another.
- **Week** is the daily average over the last 7 days. A day when the topic did not show up counts as zero.
- **Em alta** (rising) separates what is always read from what is growing now. Bubble size is how many times the topic exceeds its own normal level, and only topics at 2x or more are included.
- **"x o normal"** (times the normal level) uses the same scale for both sources. On Wikipedia, normal is the page's 60-day median. On Google, it comes from the growth Google reports, which is capped at 1,000% (11x).
- **Interests** sit inside the categories: Vasco and Botafogo (football clubs) under Sports; data analysis and AI under Politics and economy; films, series, books, games, anime, design and visual arts under Arts. Each one splits into parts when opened. For Vasco: squad, former players, coaches, club and matches. Membership comes from Wikipedia categories, and pages outside the day's most read list are included too.
- Terms and pages about the same topic become a single bubble. The biggest search and the most read page count, and the points from the two sources are added.

## Post ideas

The **Ideias** (ideas) tab turns the topics above their normal level into content briefs for two fields, graphic design and data analysis: what to post, how to do it, in which format and where to find the material.

![List of post ideas for graphic design, each one tied to a topic of the day](docs/ideias.png)

These are fixed rules, with no artificial intelligence, in `radar/ideias.py`. The type of topic (movie, brand, tax, match, holiday and others) sets the angle. Up to 10 per field, at most 2 of the same type and never the same idea twice in a day. Deaths, crimes, illnesses and private matters are left out of the ideas whenever the name, the description or the Google terms make them recognizable.

Next to them are two lists with up to 12 topics each: those furthest above normal today, also weighing their size, and those with the highest average points over the week. This way, topics the rules do not recognize show up too.

## Limitations

- Google only reports the lower bound of a search range ("more than 100 thousand"), not the exact number.
- Sometimes the rising search is a single loose word, such as "débito" (debit), and Google does not say which news it refers to. The most common ones are listed in `radar/temas.py`: they are stored in the dataset but do not appear on the page, unless the daily review names the topic.
- The two scale values came from a sample of days in 2026 and are fixed in `radar/regua.py`. They will be recalculated once the dataset has 30 days.
- The dataset started on 23/12/2026 (day/month). Until it has 7 days, Week uses the days available and says how many there are.
- A topic whose normal level is below 100 Wikipedia views (or the equivalent, about 1,000 searches) is compared with that floor, so that something small does not look like an explosion. That is why a small search with 1,000% growth shows less than 11x.
- Themes and subthemes come from automatic rules, based on the Wikipedia description or the Google category, and are sometimes wrong.

## YouTube, kept separate

The dashboard also has a YouTube-only page, with the videos trending right now and their original view counts. The API rules do not allow mixing these numbers with other sources, creating a score or storing them for more than 30 days. So YouTube adds no points and is not stored in the dataset; on the main map, the ▶ sign only tells you the topic is trending there too.

It uses the same categories as the dashboard. Music opens by genre and Games by title. The trending list YouTube provides covers music, movies and games, so Sports and Politics and economy usually have no videos, and a category without videos is hidden.

## How it works

```
GitHub Actions, twice a night
  coletar.py           ->  base/YYYY-MM-DD.json   original numbers from each source
  coletar.py universo  ->  the same file          pages related to the interests
  montar.py            ->  saida/                 one page per day, published on GitHub Pages
```

| File | What it does |
| --- | --- |
| `coletar.py` | Completes the day's file. Safe to run again: it only fetches what is missing |
| `montar.py` | Rebuilds every page from the dataset |
| `radar/` | Sources, scale, themes, universe of each interest and day-to-day comparison |
| `assuntos/` | Daily review: name, merged terms and reason with a link. Without it, fixed rules apply |
| `modelo*.html`, `mapa.js`, `estilo.css` | The page, with no external library |

To run it on your computer (plain Python, nothing to install; `pytest` for the tests):

```
py coletar.py
py coletar.py universo
py montar.py
py -m pytest
```

The `YOUTUBE_API_KEY` is optional: without it, the YouTube page and the ▶ sign do not appear.

## Sources

Google Trends (https://www.google.com/trends), Wikimedia Pageviews, Portuguese Wikipedia, Wikidata and YouTube.
