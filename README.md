# fastest-rle-encoder

[![make.fun · u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/ardanfthllh/fastest-rle-encoder/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/ardanfthllh/fastest-rle-encoder/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Entry for make.fun's "Fastest Run-Length Encoder" ($2, free entry): a
Python 3.13 program that reads one line of 1 to 900,000 lowercase
letters from `/input/<id>.in` and writes its run-length encoding to
`/output/<id>.out` — every maximal run becomes the letter followed by
its length, so `aaabbc` becomes `a3b2c1`, `abcd` becomes `a1b1c1d1`, and
ten `z`s become `z10`. Entries that pass every hidden test are ranked by
CPU time, so the deciding factor is how tight the inner loop is.

## How it works

`main.py` (Python standard library only, no network) works on bytes end
to end — one read, one write, no decoding and no regex import:

- The inner loop is a plain scan over byte values with hot names bound
  as locals. Finished runs are appended as prebuilt `letter+count`
  byte strings from a small table for counts below 32 (almost every run
  in the tests), guarded by `try`/`except` instead of a length
  comparison; only longer runs format their count directly.
- Long runs are the plain loop's weak spot, so the input is scanned in
  512-byte blocks. A block whose sampled bytes agree is verified with
  `bytes.count` (a C scan) and, if uniform, folded into the current run
  in O(1) Python work. A 900,000-letter single run therefore costs a
  handful of C scans instead of 900,000 loop iterations, while
  short-run data pays only a few byte comparisons per block.
- The line end (LF, CRLF, blank lines, or none) is stripped before
  encoding so it is never counted as a run, and the answer is written
  as one line. Input/output directories come from `MAKEFUN_INPUT_DIR` /
  `MAKEFUN_OUTPUT_DIR`, falling back to `/input` and `/output`.

Local timing on simulated hidden-test shapes (alternating letters,
random two-letter and 26-letter lines, short runs mixed with long runs,
one 900,000-letter run) put this ahead of a plain per-character loop, an
`itertools.groupby` encoder, and regex-based encoders on total time
across the shapes; see the commit history for the approach.

## Run it

```sh
MAKEFUN_INPUT_DIR=/path/to/input MAKEFUN_OUTPUT_DIR=/path/to/output \
  python3 -P -s main.py
```
