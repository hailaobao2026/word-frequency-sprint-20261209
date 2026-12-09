"""Word Frequency Sprint: fastest word counter.

Reads one English text from /input/<id>.in and writes the 100 most
frequent words to /output/<id>.out, one per line as "word count",
most frequent first, ties broken alphabetically.

A word is a maximal run of ASCII letters; counting is case-insensitive
and words are printed in lowercase. Everything else is a separator.

Speed: work on bytes only. One bytes.translate maps A-Z to a-z and every
other byte to a space, then bytes.split tokenizes in C and
collections.Counter counts with its C accelerator. No per-character
Python loop, no regex, no casefold (which would turn ß into ss).
"""

import heapq
import os
import sys
from collections import Counter

# 256-byte translate table: A-Z -> a-z, a-z unchanged, all other bytes -> space.
_TAB = bytes(
    (b + 32) if 65 <= b <= 90 else (b if 97 <= b <= 122 else 32)
    for b in range(256)
)


def top_words(data):
    counts = Counter(data.translate(_TAB).split())
    # nsmallest with key (-count, word) gives the 100 most frequent,
    # ties broken alphabetically; ~6-12x faster than a full sort when
    # the text has tens of thousands of distinct words.
    return heapq.nsmallest(100, counts.items(), key=lambda kv: (-kv[1], kv[0]))


def main():
    # The sandbox mounts the case input and the output directory at
    # /input and /output; on the process driver they arrive as the
    # MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR environment variables
    # pointing at host directories instead, so read those first.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    if os.path.isdir(in_dir):
        names = sorted(n for n in os.listdir(in_dir) if n.endswith(".in"))
        if names:
            name = names[0]
            in_path = os.path.join(in_dir, name)
            out_path = os.path.join(out_dir, os.path.splitext(name)[0] + ".out")
            with open(in_path, "rb") as f:
                data = f.read()
            top = top_words(data)
            out = "".join("%s %d\n" % (w.decode("ascii"), c) for w, c in top)
            os.makedirs(out_dir, exist_ok=True)
            with open(out_path, "wb") as f:
                f.write(out.encode("ascii"))
            os.chmod(out_path, 0o644)
            return
    # Fallback: standard input / standard output (local testing).
    data = sys.stdin.buffer.read()
    top = top_words(data)
    sys.stdout.write("".join("%s %d\n" % (w.decode("ascii"), c) for w, c in top))


if __name__ == "__main__":
    main()
