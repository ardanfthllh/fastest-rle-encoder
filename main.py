"""Fastest Run-Length Encoder entry for make.fun.

Reads the single ``<id>.in`` file from the input directory
(``MAKEFUN_INPUT_DIR``, falling back to ``/input``), run-length encodes
its one line of lowercase letters, and writes ``<id>.out`` in the output
directory (``MAKEFUN_OUTPUT_DIR``, falling back to ``/output``).

Encoding: every maximal run of the same letter becomes that letter
followed by the run length in decimal, with no separators, so
``aaabbc`` becomes ``a3b2c1`` and a single letter still gets count 1.

Speed notes (the hidden tests hold up to 900,000 letters and roughly
200,000 runs, and correct entries are ranked by CPU time):

* Work on ``bytes`` end to end: no decoding, no regex import, and the
  whole input is read and the whole answer written in one call each.
* The inner loop is a plain scan over byte values with all hot names
  bound as locals.  Finished runs are appended as prebuilt
  ``letter+count`` byte strings from a small table (counts below 32,
  which covers almost every run in the tests), so the common path
  allocates nothing per run; the table lookup is guarded by
  ``try``/``except`` instead of a length comparison, and only a run of
  32 or more falls back to formatting its count.
* Long runs are the plain loop's weak spot, so the input is scanned in
  512-byte blocks.  A block whose first, second, middle and last bytes
  agree is checked with ``bytes.count`` (a C scan); a uniform block is
  folded into the current run in O(1) Python work instead of 512 loop
  iterations.  That turns a 900,000-letter single run, and the long
  runs mixed into the large tests, into a handful of C scans, while
  short-run data pays only a few byte comparisons per block.
* Parts are accumulated in a list and joined once, newline included.
"""

import os

# PAIR[letter][count] == b"<letter><count>" for counts 0..31.
# Entries outside a-z stay None; the flush code's except clause then
# formats those (and counts >= 32) directly, so any byte still encodes.
PAIR = [
    [bytes((code,)) + str(count).encode() for count in range(32)]
    if 97 <= code <= 122
    else None
    for code in range(128)
]

BLOCK = 512


def encode(data):
    """Return the run-length encoding of ``data`` (bytes) plus a newline."""
    parts = []
    append = parts.append
    pair = PAIR
    prev = -1
    count = 0
    for start in range(0, len(data), BLOCK):
        block = data[start:start + BLOCK]
        if len(block) == BLOCK:
            first = block[0]
            if (
                first == block[1] == block[BLOCK // 2] == block[BLOCK - 1]
                and block.count(first) == BLOCK
            ):
                # Uniform block: fold it into the current run, or start
                # a new run with it after flushing the previous one.
                if first == prev:
                    count += BLOCK
                else:
                    if count:
                        try:
                            append(pair[prev][count])
                        except (IndexError, TypeError):
                            append(bytes((prev,)) + str(count).encode())
                    prev = first
                    count = BLOCK
                continue
        for ch in block:
            if ch == prev:
                count += 1
            else:
                if count:
                    try:
                        append(pair[prev][count])
                    except (IndexError, TypeError):
                        append(bytes((prev,)) + str(count).encode())
                prev = ch
                count = 1
    if count:
        try:
            append(pair[prev][count])
        except (IndexError, TypeError):
            append(bytes((prev,)) + str(count).encode())
    append(b"\n")
    return b"".join(parts)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    for name in os.listdir(input_dir):
        if not name.endswith(".in"):
            continue
        with open(input_dir + "/" + name, "rb") as handle:
            data = handle.read()
        # Strip whatever line end is present (LF, CRLF, blank lines, or
        # none) so it is never counted as a run of its own.
        answer = encode(data.rstrip(b"\r\n"))
        if not answer.endswith(b"\n"):  # grader expects one terminated line
            raise ValueError("encoded output must end with a newline")
        with open(output_dir + "/" + name[:-3] + ".out", "wb") as handle:
            handle.write(answer)


if __name__ == "__main__":
    main()
