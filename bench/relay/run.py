"""Crow Relay Bench runner: hand-off, relay and Babel matrix games.

Examples:
  python -m bench.relay.run --backend mock --game handoff --n 50
  python -m bench.relay.run --backend ollama --models qwen2.5:7b --game relay --hops 4 --n 100
  python -m bench.relay.run --backend openrouter --models deepseek/deepseek-chat:free,qwen/qwen3-coder:free \
      --game babel --n 30 --rpm 18
Keys only via env vars (OPENROUTER_API_KEY). Resumable: rows already in the CSV are skipped.
"""
import argparse
import csv
import json
import os
import re
import time
import urllib.request

from crowzip import core, tok
from crowzip.codebook import legend
from bench.relay.gen import ASK, FIELDS, FORWARD, dataset, grade
from bench.relay.offline import wire as offline_wire

CONDITIONS = ["english", "crow", "crow+legend", "lossy35"]
ENDPOINTS = {"ollama": "http://localhost:11434/v1", "openrouter": "https://openrouter.ai/api/v1"}


def wire(cond, text):
    return offline_wire("crow" if cond.startswith("crow") else cond, text)


def system_prompt(cond, base):
    if cond == "crow+legend":
        return base + "\n\nMessages use crow code, a compact agent language. Legend:\n" + legend(core.default_book())
    if cond == "crow":
        return base + "\n\nMessages may use a compact shorthand."
    return base


class Mock:
    """Perfect reader: extracts facts from the (decoded) text by regex. Tests the pipeline, not models."""

    def __call__(self, model, system, user):
        t = core.decode(user)
        low = t.lower()
        find = lambda rx: (re.search(rx, t) or [None, ""])[1] if re.search(rx, t) else ""
        owner = next((o for o in ["codex", "claude", "grok", "deepseek", "qwen", "glm", "kimi"] if o in low), "")
        day = next((d for d in ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"] if d in low), "")
        cond = ("tests pass" if re.search(r"tests? (are )?(pass|green)", low) else "review approved"
                if re.search(r"review|approv", low) else "no secrets" if "secret" in low else "none")
        if "JSON" not in system:
            return user, tok.worst(system + user), tok.worst(user)
        out = json.dumps({"task": find(r"\b(T\d+)\b"), "action": find(r"\b([A-Z]{3,})\b"),
                          "path": find(r"\b([\w/]+\.\w+)\b"), "number": find(r"(?:line|port|#)\s?(\d+)"),
                          "owner": owner, "deadline": day, "condition": cond})
        return out, tok.worst(system + user), tok.worst(out)


class OpenAICompat:
    def __init__(self, backend, rpm):
        self.base = ENDPOINTS[backend]
        self.key = os.environ.get("OPENROUTER_API_KEY", "") if backend == "openrouter" else "ollama"
        self.gap = 60.0 / rpm if rpm else 0
        self.last = 0.0

    def __call__(self, model, system, user):
        wait = self.gap - (time.time() - self.last)
        if wait > 0:
            time.sleep(wait)
        body = json.dumps({"model": model, "temperature": 0, "max_tokens": 300,
                           "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}).encode()
        req = urllib.request.Request(self.base + "/chat/completions", body,
                                     {"Content-Type": "application/json", "Authorization": f"Bearer {self.key}"})
        for attempt in range(5):
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    d = json.load(r)
                break
            except Exception:
                time.sleep(10 * (attempt + 1))
        else:
            raise RuntimeError("backend unreachable")
        self.last = time.time()
        out = d["choices"][0]["message"]["content"] or ""
        u = d.get("usage") or {}
        return out, u.get("prompt_tokens") or tok.worst(system + user), u.get("completion_tokens") or tok.worst(out)


def play(call, chain, cond, item):
    """chain = list of models; all but the last forward, the last extracts. Returns metrics dict."""
    msg = wire(cond, item["text"])
    tokens = 0
    for m in chain[:-1]:
        msg, p, c = call(m, system_prompt(cond, FORWARD), msg)
        tokens += p + c
    out, p, c = call(chain[-1], system_prompt(cond, ASK), msg)
    tokens += p + c
    from bench.relay.gen import parse
    per, intact = grade(parse(out), item["gold"])
    return {"tokens": tokens, "intact": int(intact), **{f"ok_{f}": int(per[f]) for f in FIELDS}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="mock", choices=["mock", "ollama", "openrouter"])
    ap.add_argument("--models", default="mock")
    ap.add_argument("--game", default="handoff", choices=["handoff", "relay", "babel"])
    ap.add_argument("--hops", type=int, default=4)
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--rpm", type=float, default=0)
    ap.add_argument("--conditions", default=",".join(CONDITIONS))
    a = ap.parse_args()
    call = Mock() if a.backend == "mock" else OpenAICompat(a.backend, a.rpm)
    models = a.models.split(",")
    if a.game == "handoff":
        plans = [("handoff", [m], m, m, 1) for m in models]
    elif a.game == "relay":
        plans = [(f"relay{h}", [models[i % len(models)] for i in range(h)], models[0], models[(h - 1) % len(models)], h)
                 for h in range(1, a.hops + 1)]
    else:
        plans = [("babel", [s, r], s, r, 2) for s in models for r in models]
    out_path = f"paper/relay_{a.game}_{a.backend}.csv"
    done = set()
    if os.path.exists(out_path):
        with open(out_path) as fh:
            done = {(r["plan"], r["sender"], r["receiver"], r["condition"], r["id"]) for r in csv.DictReader(fh)}
    fields = ["plan", "sender", "receiver", "hops", "condition", "id", "tokens", "intact"] + [f"ok_{f}" for f in FIELDS]
    new = not os.path.exists(out_path)
    with open(out_path, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        if new:
            w.writeheader()
        for plan, chain, s, r, h in plans:
            for cond in a.conditions.split(","):
                for item in dataset(a.n):
                    key = (plan, s, r, cond, str(item["id"]))
                    if key in done:
                        continue
                    res = play(call, chain, cond, item)
                    w.writerow({"plan": plan, "sender": s, "receiver": r, "hops": h, "condition": cond, "id": item["id"], **res})
                    fh.flush()
    summarize(out_path)


def summarize(path):
    from collections import defaultdict
    agg = defaultdict(lambda: [0, 0, 0])
    with open(path) as fh:
        for r in csv.DictReader(fh):
            k = (r["plan"], r["sender"], r["receiver"], r["condition"])
            agg[k][0] += 1
            agg[k][1] += int(r["intact"])
            agg[k][2] += int(r["tokens"])
    print(f"{'plan':8s} {'sender→receiver':28s} {'condition':12s} {'intact':>7s} {'IH/kT':>7s}")
    for (p, s, r, c), (n, i, t) in sorted(agg.items()):
        print(f"{p:8s} {s[:13] + '→' + r[:13]:28s} {c:12s} {i / n:7.1%} {1000 * i / t:7.2f}")


if __name__ == "__main__":
    main()
