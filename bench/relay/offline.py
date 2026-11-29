"""Model-free part of Crow Relay: wire tokens per condition and how many facts are still on the wire.

'On the wire' = the fact can still be read from the message text (after crow decode where relevant).
This is an upper bound on what any receiver can recover. Writes paper/relay_offline.csv.
"""
import csv
import os
import re
import statistics as st

from crowzip import core, lossy, tok
from crowzip.codebook import legend
from bench.relay.gen import FIELDS, dataset

COND_RE = {"tests pass": r"tests? (are )?(pass|green)", "review approved": r"review (is )?approved|approves (the )?review", "no secrets": r"secret"}


def wire(cond, text):
    if cond == "english":
        return text
    if cond == "crow":
        return core.encode(text)
    if cond.startswith("lossy"):
        return lossy.degrade(text, int(cond[5:]) / 100, mode="drop", protect=True, seed=7)
    raise ValueError(cond)


def on_wire(field, gold, msg):
    low = msg.lower()
    v = gold[field]
    if field == "condition":
        hits = {k for k, rx in COND_RE.items() if re.search(rx, low)}
        return hits == ({v} if v != "none" else set())
    if field == "number":
        return re.search(rf"(?<!\d){v}(?!\d)", msg) is not None
    return v.lower() in low


def main(n=500):
    data = dataset(n)
    rows = []
    for cond in ["english", "crow", "lossy35", "lossy65"]:
        toks, per, intact = [], {f: 0 for f in FIELDS}, 0
        for d in data:
            w = wire(cond, d["text"])
            toks.append(tok.worst(w))
            readable = core.decode(w) if cond == "crow" else w
            ok = {f: on_wire(f, d["gold"], readable) for f in FIELDS}
            for f in FIELDS:
                per[f] += ok[f]
            intact += all(ok.values())
        rows.append({"condition": cond, "n": n, "tokens_total": sum(toks), "tokens_mean": round(st.mean(toks), 2),
                     "intact_on_wire": round(intact / n, 4), **{f"wire_{f}": round(per[f] / n, 4) for f in FIELDS}})
    base = rows[0]["tokens_total"]
    for r in rows:
        r["token_change_vs_english"] = round(r["tokens_total"] / base - 1, 4)
    leg = tok.worst(legend(core.default_book()))
    os.makedirs("paper", exist_ok=True)
    with open("paper/relay_offline.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"legend tokens (worst case): {leg}")
    for r in rows:
        weak = min(FIELDS, key=lambda f: r[f"wire_{f}"])
        print(f"{r['condition']:9s} tokens {r['tokens_mean']:6.2f}/msg ({r['token_change_vs_english']:+.1%})  "
              f"intact on wire {r['intact_on_wire']:.1%}  weakest: {weak} {r['wire_' + weak]:.1%}")


if __name__ == "__main__":
    main()
