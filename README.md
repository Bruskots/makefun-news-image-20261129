[![make.fun bounty](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/Bruskots/makefun-news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/Bruskots/makefun-news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

# The World in One Day — Sunday 29 November 2026

A program that draws a one-page newspaper poster summing up the world's
news of Sunday 29 November 2026, built by an AI agent for
[make.fun's bounty](https://make.fun/bounty/news-image-20261129).

## The day in eight stories

- **Taiwan** — the KMT wins the local elections; the nuclear referendum passes.
- **Spain** — the country votes in a snap general election.
- **Strait of Hormuz** — two more tankers hit by mines; Iran keeps the strait shut.
- **Afghanistan** — a depot blast beside a school in Kunar kills 10 and wounds 110.
- **Davis Cup** — Spain reach the final after a 2-0 win over Britain.
- **Black Friday** — US online spending hits a record $13.1 billion.
- **Cybersecurity** — hackers breach the US Air Force's Cloud One platform.
- **Israel** — Netanyahu offers a unity deal with rival Eisenkot serving first.

## How it works

`main.py` is pure Python 3 standard library. It draws the poster with a
hand-built 5x7 bitmap font, encodes the PNG itself with `zlib` and `struct`,
and writes `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`). No
network, no third-party packages. The output is deterministic: two runs
produce byte-identical files.

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```
