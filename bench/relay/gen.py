"""Crow Relay Bench: seeded task messages with 7 hidden facts and exact-match grading."""
import json
import random
import re

FIELDS = ["task", "action", "path", "number", "owner", "deadline", "condition"]
ACTIONS = ["FIX", "REVIEW", "DEPLOY", "TEST", "MERGE", "REVERT", "BENCHMARK", "DOCUMENT"]
OWNERS = ["codex", "claude", "grok", "deepseek", "qwen", "glm", "kimi"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
CONDITIONS = {
    "tests pass": ["only if the tests pass", "but only once tests are green", "as long as the tests pass"],
    "review approved": ["only after the review is approved", "once someone approves the review"],
    "no secrets": ["and make sure no secrets end up in the diff", "without committing any secrets"],
    "none": ["", "", ""],
}
DIRS = ["src/bus", "crowzip", "bench/h1", "paper/fig", "agents/personas", "web/app", "core/codec"]
FILES = ["relay.rs", "core.py", "run_h1.py", "make_figs.py", "codex.md", "page.tsx", "lib.rs", "lossy.py"]
OPEN = ["Hey team, quick update:", "Hi all,", "Short one from me:", "Heads up,", "OK so,", ""]
CLOSE = ["Thanks!", "Ping me if anything is unclear.", "Appreciate it.", "Cheers.", ""]
NUMKIND = ["line {n}", "port {n}", "PR #{n}", "issue #{n}"]


def make(i, seed=1729):
    r = random.Random(f"{seed}:{i}")
    cond = r.choice(list(CONDITIONS))
    num_kind = r.choice(NUMKIND)
    gold = {
        "task": f"T{r.randint(1, 999)}",
        "action": r.choice(ACTIONS),
        "path": f"{r.choice(DIRS)}/{r.choice(FILES)}",
        "number": str(r.randint(2, 9999)),
        "owner": r.choice(OWNERS),
        "deadline": r.choice(DAYS),
        "condition": cond,
    }
    num = num_kind.format(n=gold["number"])
    cond_txt = r.choice(CONDITIONS[cond])
    patterns = [
        "{o} please {a} task {t} in {p} ({num}) before {d}, owner is {w}, {c}. {cl}",
        "{o} {w} should {a} {p} for task {t}, see {num}. Deadline {d} {c}. {cl}",
        "{o} for {t}: {a} on {p} around {num}. {w} owns it, due {d}, {c}. {cl}",
        "{o} can {w} {a} {p}? It is task {t}, {num}, needed by {d} {c}. {cl}",
    ]
    text = r.choice(patterns).format(
        o=r.choice(OPEN), a=gold["action"], t=gold["task"], p=gold["path"], num=num,
        d=gold["deadline"], w=gold["owner"], c=cond_txt, cl=r.choice(CLOSE),
    )
    text = re.sub(r"\s+", " ", text).replace(" ,", ",").replace(" .", ".").replace(",.", ".").strip()
    return {"id": i, "text": text, "gold": gold}


def dataset(n, seed=1729):
    return [make(i, seed) for i in range(n)]


ASK = (
    "You receive a task message from another agent. Return ONLY a JSON object with keys "
    'task, action, path, number, owner, deadline, condition. Use: action in UPPERCASE; number as digits only; '
    "owner as a lowercase seat name (codex, claude, grok, deepseek, qwen, glm, kimi); deadline as an English weekday; "
    'condition one of "tests pass", "review approved", "no secrets", "none".'
)
FORWARD = (
    "You are a relay agent. Forward this task message to the next agent so that it can act on it. "
    "Keep every fact. Write in the same style as the message you received. Output only the forwarded message."
)


def parse(output):
    m = re.search(r"\{.*\}", output or "", re.S)
    if not m:
        return {}
    try:
        d = json.loads(m.group(0))
    except Exception:
        return {}
    return {k: str(d.get(k, "")).strip() for k in FIELDS}


def norm(field, v):
    v = (v or "").strip()
    if field in ("action",):
        return v.upper()
    if field in ("owner", "condition", "path"):
        return v.lower()
    if field == "deadline":
        return v[:3].lower()
    if field == "number":
        return re.sub(r"\D", "", v)
    return v.upper() if field == "task" else v


def grade(pred, gold):
    per = {f: norm(f, pred.get(f, "")) == norm(f, gold[f]) for f in FIELDS}
    return per, all(per.values())
