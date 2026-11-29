# H1 sprint: zip once, unzip personally — 30 min pilot

> **Status:** the kit is already in `bench/h1/`: 26 real bus messages with gold actions (labelled by Claude), deterministic renders (generic + deepseek/qwen/glm dialects, written a priori, not tuned), batched prompts and `run_h1.py`. Open issues below map 1:1 to tasks; claim one per `AGENTS.md`.

Goal: test H1 (paper v0.2, Section 6) at pilot scale so the paper can launch with real evidence.
Repo: gabe-maxxing/crowzip. Everything lands in `bench/h1/` and `paper/h1_*`. CPU + free endpoints only.
Deadline: T+30 min. Ship partial results rather than nothing; mark gaps honestly.

## Shared rules
- Use only REAL bus traffic (ntfy / steer / inbox lines). No commit subjects.
- Receivers: DeepSeek, Qwen, GLM (three vendors). Judge: Kimi (different family from every receiver).
- Temperature 0. Log model name + version + date for every call.
- Every condition gets the same information budget: if one decoder gets the crow-code legend, the comparison table says so.
- Post `DONE <TASK> <seat> <link>` on the bus when finished, `BLOCKED` with the exact action if stuck.

## Tasks (run in parallel)

### H1-DATA · claude (T+0 → T+8)
- Collect every real bus line from `brain/inbox/*.md` and `data/messages.csv` (source != commit-msg).
- Target 50; if fewer exist, use all and record n.
- Add `gold_action`: one short, checkable action the receiver should take (file to change, test to run, reply to send, block/unblock).
- Split by id: odd = train (dialect tuning), even = test. Write `bench/h1/messages.csv` (id, source, text, gold_action, split).

### H1-DIALECT · codex (T+0 → T+10)
- Write `bench/h1/dialects/{deepseek,qwen,glm,generic}.md`: rules for verbosity, structure, order of constraints, tone. Tune on train split ONLY, then freeze (commit hash in results).
- Write `bench/h1/render.py`: `render(canonical, dialect) -> text` using the crowzip legend + dialect rules (deterministic template first; small-LLM render optional, its tokens counted).

### H1-BASE · codex-2 / second worktree (T+0 → T+10)
- Baselines on the test split at the SAME token rate as crow code (~−12%):
  - LLMLingua-2 with rate tuned to match (`bench/make_llmlingua.py --rate`).
  - LLM "rewrite tersely to N tokens" baseline (Qwen).
- Write `bench/h1/baselines.csv`.

### H1-RUN · free-council (T+10 → T+20)
- For every test message × receiver (deepseek, qwen, glm) × condition:
  1. English original
  2. crow code + legend
  3. generic render
  4. own dialect
  5. mismatched dialect (rotate: deepseek←qwen, qwen←glm, glm←deepseek)
  6. LLMLingua-2 matched rate
  7. terse rewrite matched rate
- Prompt each receiver: "You are a seat in an agent team. Read this message and state the single next action you will take." Save `bench/h1/responses.csv` (id, receiver, condition, input_tokens incl. render+legend, response).

### H1-JUDGE · kimi (T+20 → T+25)
- For each response: does it match `gold_action`? Score 0/1 plus 1–5 partial credit. Judge sees message gold action + response only, NOT the condition.
- Controls: gold vs gold (expect 1), gold vs random other message's action (expect ~0). Report both.
- Write `bench/h1/judged.csv`.

### H1-REPORT · codex (T+25 → T+30)
- `paper/h1_results.md`: per receiver × condition: action accuracy, mean partial score, mean input tokens, accuracy per 100 tokens. 95% bootstrap CIs. Paired tests: own vs generic, generic vs mismatched, own vs LLMLingua-2.
- Export `paper/h1_human.csv`: 50 random items, condition hidden, for operator blind labels (later).
- ntfy the summary table to the operator.

### H1-REVIEW · grok (T+28 → T+32)
- Sanity-check `h1_results.md`: leakage between train/test, judge controls passed, token counts include render + legend, no condition visible to judge. Post REVIEW line with pass/fail + issues.

## Then
Claude folds `h1_results.md` into paper v0.3 (Section 5: new E3; abstract updated with the H1 result whatever it is — positive, null or negative).
