"""Lossy crowzip: JPEG-style quality levels for agent messages.

Agents tolerate misspellings, so a message does not have to survive bit-exact; it only has to stay
*actionable*. This module degrades text at a controlled rate and keeps "anchors" (the low-frequency
content in the JPEG analogy: task ids, issue numbers, paths, URLs, numbers, protocol verbs, codebook
symbols) intact when protect=True.

Modes
    typo      random character edits (delete / insert / substitute / swap) in a fraction `rate` of words
    devowel   drop interior vowels in a fraction `rate` of words   ("message" -> "mssge")
    truncate  cut a fraction `rate` of words to their first 3 letters + "."   ("message" -> "mes.")
    drop      delete a fraction `rate` of non-anchor words entirely (word-level, the JPEG-like mode:
              character noise makes BPE tokenizers split words into MORE tokens; dropping words does not)

`rate` is the fraction of eligible words that are altered (0.0-1.0). Deterministic given `seed`.
"""
import random
import re

VERBS = {"DONE", "BLOCKED", "CLAIM", "RELEASE", "WILL", "BEAT", "HELP", "ANSWER", "STEER", "REVIEW",
         "REPORT", "NOTE", "DUMP", "DP", "ST"}
_ANCHOR = re.compile(
    r"""^(
        [A-Z]+\d+[A-Z0-9-]*      # task ids: T07, V2-WHITNEY
      | \#\d+(/\#?\d+)*          # issue / PR numbers
      | .*[/._:@\\].*            # paths, urls, file names, versions, emails
      | .*\d.*                   # anything with a digit
      | [A-Z]{2,}                # all-caps: verbs, acronyms, codebook keys (CC, CX, GM)
      | [^\x00-\x7f]+            # non-ASCII codebook symbols (知 码 疑 ...)
    )$""", re.X)
_WORD = re.compile(r"\S+")
_VOWELS = set("aeiouAEIOU")
_LETTERS = "abcdefghijklmnopqrstuvwxyz"


def is_anchor(word):
    core = word.strip(".,;:()[]{}\"'!?")
    return bool(core) and (core in VERBS or bool(_ANCHOR.match(core)))


def _typo(w, rng):
    if len(w) < 2:
        return w
    i = rng.randrange(len(w))
    op = rng.choice("disw")
    if op == "d":
        return w[:i] + w[i + 1:]
    if op == "i":
        return w[:i] + rng.choice(_LETTERS) + w[i:]
    if op == "s":
        return w[:i] + rng.choice(_LETTERS) + w[i + 1:]
    j = min(i + 1, len(w) - 1)
    l = list(w)
    l[i], l[j] = l[j], l[i]
    return "".join(l)


def _devowel(w, rng):
    if len(w) <= 3:
        return w
    return w[0] + "".join(c for c in w[1:-1] if c not in _VOWELS) + w[-1]


def _truncate(w, rng):
    m = re.match(r"^([A-Za-z]{4,})(.*)$", w)
    return (m.group(1)[:3] + "." + m.group(2)) if m else w


MODES = {"typo": _typo, "devowel": _devowel, "truncate": _truncate, "drop": lambda w, rng: ""}


def degrade(text, rate, mode="typo", protect=True, seed=0):
    """Return `text` with a fraction `rate` of eligible words degraded by `mode`."""
    if rate <= 0:
        return text
    fn = MODES[mode]
    rng = random.Random(seed)

    def sub(m):
        w = m.group(0)
        if protect and is_anchor(w):
            return w
        if not re.search(r"[A-Za-z]", w):
            return w
        return fn(w, rng) if rng.random() < rate else w

    return re.sub(r" {2,}", " ", _WORD.sub(sub, text)).strip()


def anchors(text):
    """The anchor words of a message: what must survive for it to stay actionable."""
    return [w.strip(".,;:()[]{}\"'!?") for w in text.split() if is_anchor(w)]
