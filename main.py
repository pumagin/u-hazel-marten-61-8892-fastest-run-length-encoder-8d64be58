"""Fastest run-length encoder.

Reads the single file in /input (one line of lowercase letters) and writes
its run-length encoding (letter + decimal run length, no separators) to the
matching .out file in /output.

Two C-speed strategies, chosen from an 8 KiB sample of the input:

* Mostly length-1 runs: interleave every letter with "1" using strided
  bytearray assignment (done in C), then collapse the few longer runs with
  one regex substitution whose replacement is cached per distinct run.
* Longer runs on average: one regex findall of ``a+|b+|...`` returns every
  run as a bytes object; mapping those through a lazily-filled dict cache
  (run bytes -> encoded bytes) and joining is all C-level looping.  The
  alternation is ordered by letter frequency in the sample, because the
  regex engine tries alternatives left to right at every position, so
  putting the common letters first (e.g. x, y, z) is much faster.
"""

import re
from os import listdir


class _RunTable(dict):
    """Cache mapping a run (b'aaa') to its encoding (b'a3')."""

    def __missing__(self, run):
        encoded = run[:1] + str(len(run)).encode()
        self[run] = encoded
        return encoded


class _CollapseTable(dict):
    """Cache mapping an interleaved run (b'a1a1a1') to its encoding (b'a3')."""

    def __missing__(self, interleaved):
        encoded = interleaved[:1] + str(len(interleaved) // 2).encode()
        self[interleaved] = encoded
        return encoded


_COLLAPSE = re.compile(rb"(?P<c>[a-z])1(?:(?P=c)1)+")


def _encode_interleaved(data):
    # data has no trailing line end here.
    n = len(data)
    out = bytearray(2 * n)
    out[0::2] = data
    out[1::2] = b"1" * n
    table = _CollapseTable()
    return _COLLAPSE.sub(lambda m: table[m.group(0)], bytes(out))


def _encode_runs(data, sample):
    # Order the alternation by descending letter frequency in the sample;
    # letters absent from the sample still appear (at the end) so the
    # pattern stays correct for the whole input.  The pattern only matches
    # a-z, so a trailing line end in data is ignored automatically.
    present = sorted(set(sample), key=lambda c: -sample.count(c))
    order = present + [c for c in range(97, 123) if c not in present]
    pattern = re.compile(b"|".join(bytes([c]) + b"+" for c in order))
    return b"".join(map(_RunTable().__getitem__, pattern.findall(data)))


def encode(data):
    if len(data) < 8192:
        data = data.rstrip(b"\r\n")
        if not data:
            return b""
        sample = data
    else:
        sample = data[:8192]
    # Count equal adjacent pairs in the sample with big-int arithmetic:
    # byte i of x ^ (x >> 8) is sample[i] ^ sample[i-1], which is zero
    # exactly where two neighbouring letters are equal.
    x = int.from_bytes(sample, "big")
    equal_pairs = (x ^ (x >> 8)).to_bytes(len(sample), "big").count(0)
    runs = len(sample) - equal_pairs
    average_run = len(sample) / runs
    distinct = len(set(sample))
    # Crossover measured locally: with a small alphabet the regex
    # alternation is cheap, so it wins once runs average ~1.3 letters;
    # with all 26 letters it tries ~13 alternatives per run, so the
    # interleave strategy stays ahead up to an average run of ~2.2.
    threshold = 1.3 if distinct <= 4 else 2.2 if distinct >= 13 else 1.7
    if average_run < threshold:
        return _encode_interleaved(data.rstrip(b"\r\n"))
    return _encode_runs(data, sample)


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as fh:
        data = fh.read()
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "wb") as fh:
        fh.write(encode(data))


if __name__ == "__main__":
    main()
