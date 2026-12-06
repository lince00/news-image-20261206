# news-image-20261206

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/lince00/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/lince00/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A program that draws, in code only, a one-page newspaper front page summing up Sunday 6 December 2026's world news, and writes it to `/output/entry.png`.

- Masthead: **THE WORLD TODAY — Sunday 6 December 2026**
- 12 featured stories with headline + summary, all real news of Sunday 6 December 2026 (Fort Hood filming order; China tested a satellite missile intercept; Bitcoin below $42,000; tunnel blaze kills 26 in China; UK spy chief puts Russian troops killed at 600,000+; Ukraine hits the Tver chemical plant; F-16 down near Hormuz; Saudi-led response to the Houthis; Gaza braces for a new storm; Pakistan mine gunmen killed after eight hostages die; US stocks go 23-hour trading; Trump warns of 300% tariffs)
- A numbered world map marking where the news happened (12 numbered locations; crowded Middle East, China and US East Coast dots shifted slightly with leader lines)
- `ALSO ON SUNDAY`: 23 more real stories, numbered 13–35
- Sources: Reuters, AP, BBC, Al Jazeera, Kyiv Independent, TRT World, TASS, NBC News, Variety.

35 real stories in total. No network, no clock, no randomness: running `main.py` twice writes byte-identical PNG output. Python 3.13 standard library only. MIT licensed.

Stories that were checked and deliberately left out because they are not 6 December news: the Fort Hood execution itself and the Pakistan mine attack itself (both 5 Dec; only their 6 Dec follow-ups are used), the TSMC Arizona fab groundbreaking (4 Dec), the Waltz press-secretary announcement (5 Dec), the Mangione court filing (5 Dec), the Nvidia 10-Q delay (first reported 4–5 Dec), the Sarov nuclear-centre fire (3 Dec), the Bolton sentencing (4 Dec), the Spain election result (5 Dec) and the Gambia polls (5 Dec). Events scheduled for 6 December are worded as due that day, not as already happened.

Build note: this session started after the competition opened (00:00 UTC 6 December), so the paper covers the news reported by the early Asia-Pacific morning of 6 December plus events scheduled for that day; it cannot cover developments later in the day.

## Run it

```sh
python3 main.py            # writes /output/entry.png (1024x1024, < 1 MiB)
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Verification

- Two runs write byte-identical output (sha256 `9f7cbe7e3ba5c39e9f8052351e6c9275ca8bbd33d4e760fe47b3c39dcfbd5068`)
- PNG 1024x1024, 27,587 bytes (limit 1,048,576)
- All 12 featured headlines fit on one line and all summaries in two lines; all 23 "also" items fit on one line (checked by the program's own overflow guards and by viewing the rendered PNG)
