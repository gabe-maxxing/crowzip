"""crowzip command line.

  crowzip encode "<text>"        compress (reads stdin if no text)
  crowzip decode "<crowzip>"     deterministic unzip to terse English
  crowzip codebook [--rebuild]   print the legend (rebuild = re-run the min-max search)
  crowzip count "<text>"         tokens per tokenizer
  crowzip pack <path...> -o x.crow [--persona N] [--profile N] [--crow]
  crowzip unpack x.crow [-o dir] [--persona N]
  crowzip info x.crow
"""
import argparse
import os
import sys
from . import core, codebook as cb, tok, container


def main(argv=None):
    p = argparse.ArgumentParser(prog="crowzip")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("encode", "decode", "count"):
        sp = sub.add_parser(name)
        sp.add_argument("text", nargs="?")
    sp = sub.add_parser("codebook")
    sp.add_argument("--rebuild", action="store_true")
    sp = sub.add_parser("pack", help="pack files/folders into a .crow archive")
    sp.add_argument("paths", nargs="+")
    sp.add_argument("-o", "--out")
    sp.add_argument("--persona")
    sp.add_argument("--profile")
    sp.add_argument("--crow", action="store_true", help="store text files as crow code (lossy, smaller)")
    sp = sub.add_parser("unpack", help="unpack a .crow archive")
    sp.add_argument("archive")
    sp.add_argument("-o", "--out", default=".")
    sp.add_argument("--persona")
    sp = sub.add_parser("info", help="show what is inside a .crow archive")
    sp.add_argument("archive")
    a = p.parse_args(argv)

    try:
        if a.cmd == "pack":
            out = a.out or (os.path.basename(os.path.normpath(a.paths[0])) + ".crow")
            n, size = container.pack(a.paths, out, a.persona, a.profile, a.crow)
            print(f"packed {n} file(s) -> {out} ({size} bytes)")
            return 0
        if a.cmd == "unpack":
            _, written = container.unpack(a.archive, a.out, a.persona)
            print(f"unpacked {len(written)} file(s) -> {a.out}")
            return 0
        if a.cmd == "info":
            print(container.info(a.archive))
            return 0
    except (container.CrowError, OSError) as e:
        print(f"crowzip: {e}", file=sys.stderr)
        return 1

    if a.cmd == "codebook":
        if a.rebuild:
            book = cb.build()
            cb.save(book, core.DEFAULT_BOOK)
        else:
            book = core.default_book()
        print(cb.legend(book))
        return 0
    text = a.text if a.text is not None else sys.stdin.read()
    if a.cmd == "encode":
        print(core.encode(text))
    elif a.cmd == "decode":
        print(core.decode(text))
    else:
        for t in tok.BENCH:
            print(f"{t:12s} {tok.count(text, t)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
