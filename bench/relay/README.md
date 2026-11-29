# Crow Relay Bench · 鸦传基准

An intuitive benchmark for one question: **does a task survive the trip between agents, and what did the trip cost?**

It is the telephone game (telefoonspel, 传话游戏) for AI agents. A task message leaves one agent, passes through other agents from other model families, and someone at the end has to act on it. Either the task arrives intact or it doesn't. Every token spent along the way is counted.

## Why a new benchmark

Existing multi-agent benchmarks (MASBench, SILO-Bench, COMMA, AgentPrune setups) measure task accuracy of a whole system, with communication cost as a side metric. That mixes up "the agents were not smart enough" with "the message got garbled". Crow Relay isolates the message:

- **Graded without a judge.** Every message hides 7 known facts. The receiver returns them as JSON; grading is exact match. No LLM judge, no opinion, cheap enough for small local models.
- **Never seen before.** Messages are generated from a seed, so there is nothing to memorise and an unlimited held-out set.
- **Fits in one picture.** Survival curves and a sender × receiver heatmap are readable by anyone.

## The four games

| Game | Question | Picture |
|---|---|---|
| **1. Hand-off** (交接) | One hop: does the receiver get every fact right? | bar per condition |
| **2. Relay** (传话) | N hops across model families (1–8): how many facts survive? | survival curve |
| **3. Babel matrix** (巴别矩阵) | Which sender → receiver pairs misunderstand each other, and does a per-receiver dialect fix the off-diagonal? | 7 × 7 heatmap |
| **4. Budget race** (预算赛) | With a fixed token budget, how many tasks reach their target intact? | race bars |

## The facts inside every message

`task` (T-id) · `action` (FIX, REVIEW, DEPLOY, …) · `path` · `number` (line, port, PR) · `owner` (agent seat) · `deadline` (weekday) · `condition` (e.g. only if tests pass)

## Headline metric

**Intact hand-offs per 1,000 tokens (IH/kT).** A hand-off is intact when all 7 facts arrive exactly. Tokens are **all** tokens: prompts, outputs, every hop, and the crow legend when it is used. That is the cost a team actually pays, which reviewers of earlier multi-agent work asked for.

Secondary: fact survival per field (which fact breaks first), tokens per hop, latency.

## Conditions

| Condition | Message on the wire |
|---|---|
| `english` | Natural English, with the filler real agents write |
| `crow` | crowzip encoding, no legend |
| `crow+legend` | crowzip encoding, legend in the system prompt once |
| `lossy35` | English with 35% of non-anchor words dropped |
| `dialect` | crow rendered for the receiving model (H1) |

## Run

```bash
python -m bench.relay.offline                     # tokens + encoding fidelity, no model needed
python -m bench.relay.run --backend mock          # pipeline test, oracle receiver
python -m bench.relay.run --backend ollama --model qwen2.5:7b --n 200
python -m bench.relay.run --backend openrouter --model deepseek/deepseek-chat:free --n 50 --rpm 18
```

Keys only via environment variables (`OPENROUTER_API_KEY`). Results go to `paper/relay_*.csv`.
