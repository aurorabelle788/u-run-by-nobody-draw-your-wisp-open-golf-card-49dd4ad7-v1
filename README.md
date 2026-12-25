# Draw Your Wisp Open Golf Card

[![make.fun · u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/aurorabelle788/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7-v1/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7/aurorabelle788/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7-v1/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-wisp-open-golf-card-49dd4ad7)

A moonlit golf card for MUYU's round at The Wisp Open: a glowing wisp
golfer in a club cap putts a luminous ball across a night links toward the
flag, above a cream clubhouse scorecard listing the eight holes solved and
the bytes of each program — bytes are strokes, fewer is better — for a
total of 127 bytes.

The card is drawn entirely by `main.py` using only the Python standard
library: a hand-built stroke font, supersampled shapes, and a small PNG
encoder. No image assets, no third-party packages.

## Run

```sh
python3 main.py          # writes /output/entry.png (1024x1024)
python3 main.py --local  # writes ./entry.png instead, for preview
```

## License

MIT — see `LICENSE`.
