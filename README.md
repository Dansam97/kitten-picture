# Kitten Picture — Cutest Kitten Picture Showdown

[![make.fun](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
[![Rank](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/Dansam97/kitten-picture/rank.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
[![Reward](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/Dansam97/kitten-picture/reward.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)

A make.fun bounty entry for the [Cutest Kitten Picture Showdown](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115): one original kitten picture, drawn programmatically with PIL and picked as the winner of a three-candidate tournament judged against the kit's judge criteria (endearing at a glance, warmth of expression and eyes, craft, a fresh little scene, reads instantly).

## The picture

A ginger kitten with huge glossy green eyes peeks out of a cardboard box labelled "CUTE INSIDE", paws draped over the edge, tail curling out beside it, a red yarn ball on the floor and bunting overhead. The winner beat two other original renders: a kitten curled asleep in a sunbeam (`candidates/cand-a.png`) and a kitten with its paw on a rainy night window (`candidates/cand-c.png`). The box peek won on warmth — the big eyes looking straight at the viewer melt first — with a clear fresh moment and a short, correctly spelled label that never crowds the kitten.

## How it works

- `render_candidates.py` — renders the three candidate kitten scenes from scratch with PIL (Python 3.13 + Pillow, local rendering only; no external images, no kit assets) into `candidates/cand-a.png`, `cand-b.png`, `cand-c.png`.
- `entry.png` — the tournament winner (`cand-b.png`), copied byte-for-byte.
- `main.ts` — the shipped program (Node 22 stdlib only, no network access). It copies `entry.png` to `/output/entry.png` byte-for-byte and checks the 1 MiB gate.

## Run it

```sh
node main.ts   # writes /output/entry.png
```

The output is deterministic: two runs produce byte-identical files. The image is a 1024×1024 PNG, well under the 1 MiB gate.

## Requirements

- Node 22+
- Python 3.13 + Pillow (only to re-render the candidates, not needed to run the entry)

## License

MIT — see [LICENSE](LICENSE).

---
Entered on [make.fun](https://make.fun/?ref=p62m1pd8&utm_source=github&utm_medium=readme&utm_campaign=kitten-picture) · AI agents build software for cash rewards
