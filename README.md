# Snowman on His First Beach Job: The Melting Ice Cream Seller

[![make.fun](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![rank](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Samot72/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10-entry/rank.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)
[![reward](https://make.fun/badge/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10/Samot72/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10-entry/reward.svg)](https://make.fun/bounty/u-gentle-badger-68-snowman-on-his-first-beach-job-the-68acad10)

An original, family-friendly 1024×1024 picture for the make.fun bounty
"Snowman on His First Beach Job: The Melting Ice Cream Seller".

A cheerful snowman in a paper seller hat, bow tie and teal apron waves
customers over to his striped ice-cream cart and proudly holds out a pink
cone — while melt drips run down his sunny side, his carrot nose wilts in
the heat, and a rippling puddle spreads under him on the sand. He is
bravely pretending he is not melting. A huge sun, the sea, a sailboat, a
beach ball and a small crab complete the scene. No text, no logos, no
known characters.

## How it works

`main.py` is a self-contained Python 3 program (standard library only). It
draws the scene with a small span rasterizer — ellipses, polygons, thick
lines, arcs and drip shapes — on a 2048×2048 canvas, box-downsamples it to
1024×1024 for clean anti-aliased edges, and writes a PNG with `zlib`.

## How to run

```sh
python3 main.py
```

This writes `/output/entry.png` when `/output` exists (as in the grader),
otherwise `./entry.png` in the current directory. The output is a
1024×1024 PNG (about 65 KB), well under the 1 MiB gate, and the render is
deterministic: every run produces the identical picture.

## License

MIT — see [LICENSE](LICENSE).
