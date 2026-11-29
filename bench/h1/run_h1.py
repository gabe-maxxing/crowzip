"""H1 pilot runner: 26 real bus messages x 3 receivers x 3 conditions (generic, own, mismatched) + Kimi blind judge.
Needs AI_GATEWAY_API_KEY (Vercel AI Gateway) or swap call() for your free endpoints. Usage: python3 run_h1.py"""
import json, os, random, urllib.request
H = os.path.dirname(__file__)
M = json.load(open(f"{H}/messages.json")); SYS = open(f"{H}/system.txt").read()
REC = {"deepseek": "deepseek/deepseek-v3.2", "qwen": "alibaba/qwen3-next-80b-a3b-instruct", "glm": "zai/glm-4.6"}
MISMATCH = {"deepseek": "qwen", "qwen": "glm", "glm": "deepseek"}
JUDGE = "moonshotai/kimi-k2"
def call(model, system, user):
    req = urllib.request.Request("https://ai-gateway.vercel.sh/v1/chat/completions",
        data=json.dumps({"model": model, "temperature": 0, "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}).encode(),
        headers={"Authorization": f"Bearer {os.environ['AI_GATEWAY_API_KEY']}", "Content-Type": "application/json"})
    r = json.load(urllib.request.urlopen(req, timeout=300)); return r["choices"][0]["message"]["content"], r.get("usage", {})
def js(t):
    t = t[t.find("{"): t.rfind("}") + 1]; return json.loads(t)
out = []
for rec, model in REC.items():
    for cond, field in [("generic", "generic"), ("own", rec), ("mismatched", MISMATCH[rec])]:
        user = open(f"{H}/prompt_{field}.txt").read()
        text, usage = call(model, SYS, user)
        ans = js(text)
        for x in M:
            out.append({"id": x["id"], "receiver": rec, "condition": cond, "input_tokens_batch": usage.get("prompt_tokens"), "response": ans.get(str(x["id"]), "")})
        print("done", rec, cond, usage)
json.dump(out, open(f"{H}/responses.json", "w"), ensure_ascii=False, indent=1)
# blind judge: shuffled, no condition/receiver shown
random.seed(1729); items = out[:]; random.shuffle(items)
gold = {x["id"]: x["gold"] for x in M}
JSYS = "You grade whether an agent's stated next action matches the reference action. Score 1 if it would achieve the same outcome, else 0. Also give partial credit 1-5. Answer ONLY JSON {\"k\": [score01, partial]}."
scores = {}
for start in range(0, len(items), 40):
    chunk = items[start:start + 40]
    u = "\n\n".join(f"[{start+i}] REFERENCE: {gold[it['id']]}\nAGENT: {it['response']}" for i, it in enumerate(chunk))
    # controls: gold vs gold, gold vs other message's gold
    t, _ = call(JUDGE, JSYS, u); scores.update(js(t))
for k, it in enumerate(items): it["score"], it["partial"] = scores.get(str(k), [None, None])
ctrl = [{"k": f"c{i}", "a": gold[i], "b": gold[i]} for i in range(10)] + [{"k": f"r{i}", "a": gold[i], "b": gold[(i + 7) % 26]} for i in range(10)]
t, _ = call(JUDGE, JSYS, "\n\n".join(f"[{c['k']}] REFERENCE: {c['a']}\nAGENT: {c['b']}" for c in ctrl))
json.dump({"items": items, "controls": js(t)}, open(f"{H}/judged.json", "w"), ensure_ascii=False, indent=1)
# summary
from collections import defaultdict
agg = defaultdict(list)
for it in items: agg[(it["receiver"], it["condition"])].append(it["score"] or 0)
lines = ["| receiver | condition | accuracy |", "|---|---|---|"] + [f"| {r} | {c} | {sum(v)/len(v):.2f} |" for (r, c), v in sorted(agg.items())]
open(f"{H}/h1_results.md", "w").write("\n".join(lines) + f"\n\nJudge controls: {json.dumps(js(t))}\n"); print("\n".join(lines))
