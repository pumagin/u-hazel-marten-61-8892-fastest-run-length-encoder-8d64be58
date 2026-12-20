# Fastest Run-Length Encoder

[![make.fun competition](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/c/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?ref=z9221bm1)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/pumagin/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/rank.svg)](https://make.fun/c/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?ref=z9221bm1)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/pumagin/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/reward.svg)](https://make.fun/c/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?ref=z9221bm1)

Reads the single input file in `/input` — one line of 1 to 900,000
lowercase letters — and writes its run-length encoding to the matching
`.out` file in `/output`: every maximal run of the same letter becomes
that letter followed by the run length in decimal, with no separators
(`aaabbc` → `a3b2c1`, `abcd` → `a1b1c1d1`, ten `z`s → `z10`).

## Strategy

`main.py` samples the first 8 KiB (counting equal adjacent pairs with
big-int arithmetic) and picks between two C-speed strategies: when runs
are mostly length 1 it interleaves every letter with `1` via strided
bytearray assignment and collapses the few longer runs with one cached
regex substitution; otherwise it finds every run with a single
`a+|b+|...` regex — alternatives ordered by letter frequency in the
sample, since the engine tries them left to right — and maps the runs
through a lazily-filled dict cache before joining. Locally this ran
about 1.1–6.4× faster than the `itertools.groupby` reference across
synthetic cases shaped like the hidden tests (alternating letters,
random two/three/26-letter lines, and long-run mixes).

Run it with:

```sh
python3 main.py
```
