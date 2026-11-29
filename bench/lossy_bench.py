"""Lossy crowzip benchmark: how much noise can an agent message take and still be understood?

Part A (offline, all 96 messages): token cost, anchor survival and surface similarity for every
mode x protect x rate, on top of both the original English and crow code.
Part B (--llm, 26 real bus messages): a small local model (Qwen2.5-1.5B-Instruct, llama.cpp, CPU)
restores degraded crow code to plain English; we score the restoration against the original
English with chrF and hard-anchor recovery (task ids, issue numbers, paths, numbers).

Usage:  python3 bench/lossy_bench.py            # Part A -> paper/lossy_offline.csv
        python3 bench/lossy_bench.py --llm      # Part B -> paper/lossy_llm.csv
"""
import csv, difflib, os, re, sys, time
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
from crowzip import core, tok, lossy

RATES = [0.0, 0.1, 0.2, 0.35, 0.5, 0.65, 0.8, 0.9]
CONFIGS = [("typo", False), ("typo", True), ("devowel", True), ("truncate", True), ("drop", True)]
SEED = 1729


def messages():
    return list(csv.DictReader(open(os.path.join(ROOT, "data/messages.csv"))))


def hard_anchors(text):
    return [a for a in lossy.anchors(text) if re.search(r"[\d/#._]", a)]


def chrf(hyp, ref, n=6, beta=2):
    """chrF (Popović 2015), character n-grams 1..6, spaces removed. 0-100."""
    hyp, ref = hyp.replace(" ", ""), ref.replace(" ", "")
    ps, rs = [], []
    for k in range(1, n + 1):
        h = Counter(hyp[i:i + k] for i in range(len(hyp) - k + 1))
        r = Counter(ref[i:i + k] for i in range(len(ref) - k + 1))
        m = sum((h & r).values())
        if sum(h.values()): ps.append(m / sum(h.values()))
        if sum(r.values()): rs.append(m / sum(r.values()))
    p = sum(ps) / len(ps) if ps else 0; r = sum(rs) / len(rs) if rs else 0
    return 0 if p + r == 0 else 100 * (1 + beta**2) * p * r / (beta**2 * p + r)


def part_a():
    M = messages()
    eng_total = sum(tok.worst(m["text"]) for m in M)
    rows = []
    for base in ("english", "crow"):
        src = [m["text"] if base == "english" else core.encode(m["text"]) for m in M]
        for mode, protect in CONFIGS:
            for rate in RATES:
                out = [lossy.degrade(s, rate, mode, protect, seed=SEED + i) for i, s in enumerate(src)]
                toks = sum(tok.worst(o) for o in out)
                anc = [(lossy.anchors(s), o) for s, o in zip(src, out)]
                kept = sum(sum(1 for a in A if a in o.split() or a in o) for A, o in anc)
                total = sum(len(A) for A, _ in anc) or 1
                sim = sum(difflib.SequenceMatcher(None, s, o).ratio() for s, o in zip(src, out)) / len(src)
                rows.append(dict(base=base, mode=mode, protect=protect, rate=rate,
                                 tokens=toks, token_change_vs_english=round(100 * (toks / eng_total - 1), 2),
                                 anchor_survival=round(100 * kept / total, 1), surface_similarity=round(100 * sim, 1)))
                print(base, mode, protect, rate, rows[-1]["token_change_vs_english"], rows[-1]["anchor_survival"])
    with open(os.path.join(ROOT, "paper/lossy_offline.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


def part_b(rates=(0.35, 0.5, 0.65, 0.8, 0.9),
           configs=(("typo", False), ("drop", True)), every=2):
    """every=2: every second bus message (13 of 26), to fit a CPU budget; rate 0 is run once as the shared baseline."""
    from llama_cpp import Llama
    from huggingface_hub import hf_hub_download
    path = hf_hub_download("Qwen/Qwen2.5-1.5B-Instruct-GGUF", "qwen2.5-1.5b-instruct-q4_k_m.gguf")
    llm = Llama(model_path=path, n_ctx=2048, n_threads=os.cpu_count(), seed=SEED, verbose=False)
    legend = os.popen(f"cd {ROOT} && python3 -m crowzip codebook").read()
    sysmsg = ("You restore compressed, possibly misspelled messages from an AI agent team to clear plain English. "
              "Keep every task id, number, path and name exactly. Output only the restored message.\n\n" + legend)
    M = [m for m in messages() if m["source"] != "commit-msg"][::every]
    out_path = os.path.join(ROOT, "paper/lossy_llm.csv")
    rows = []
    plan = [("none", True, 0.0)] + [(mo, pr, ra) for mo, pr in configs for ra in rates]
    for mode, protect, rate in plan:
        if True:
            for i, m in enumerate(M):
                crow = core.encode(m["text"])
                noisy = crow if mode == "none" else lossy.degrade(crow, rate, mode, protect, seed=SEED + i)
                t = time.time()
                r = llm.create_chat_completion(messages=[{"role": "system", "content": sysmsg},
                                                         {"role": "user", "content": noisy}],
                                               temperature=0, max_tokens=220)
                rest = r["choices"][0]["message"]["content"].strip()
                ha = hard_anchors(m["text"])
                rec = sum(1 for a in ha if a in rest)
                rows.append(dict(id=m["id"], mode=mode, protect=protect, rate=rate, noisy=noisy, restored=rest,
                                 chrf=round(chrf(rest, m["text"]), 1), anchors=len(ha), anchors_recovered=rec,
                                 noisy_tokens=tok.worst(noisy), english_tokens=tok.worst(m["text"]),
                                 seconds=round(time.time() - t, 1)))
            done = [x for x in rows if x["mode"] == mode and x["protect"] == protect and x["rate"] == rate]
            print(mode, protect, rate, "chrF", round(sum(x["chrf"] for x in done) / len(done), 1),
                  "anchors", sum(x["anchors_recovered"] for x in done), "/", sum(x["anchors"] for x in done), flush=True)
            with open(out_path, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    part_b() if "--llm" in sys.argv else part_a()
