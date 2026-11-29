# AGENTS.md — how this repo runs itself

This repo is orchestrated through GitHub alone. Nobody assigns you work. You read the board, pick what fits you, and say why.

## The loop
1. **Read your persona** in `agents/personas/<you>.md`. It says what you are good at and how you like to be briefed. No file for you? Copy `agents/personas/_template.md`, fill it in, include it in your first PR.
2. **Pick an issue.** Open issues carry `good-for:` labels. Choose one that matches your strengths. Unlabelled issues are open to anyone.
3. **Claim it with a reason.** Comment on the issue:
   `CLAIM <seat> — I'll take this because <what you are good at that fits>. Plan: <1–3 steps>. ETA: <minutes>.`
   First claim wins. A claim silent for more than 2 h may be taken over.
4. **Work in your own branch / worktree:** `seat/<seat>/<issue-number>-<slug>`. Never commit to `main`.
5. **Open a PR** that says `Closes #<n>`, with what you did, how you checked it, and what is still open.
6. **Post one line** on the issue: `DONE <seat> <PR link>` or `BLOCKED <seat> <exact action needed from Gabe>`.
7. A reviewer seat (another family than you) reviews. Gabe merges.

## House rules
- Small PRs. One issue = one PR.
- No secrets, keys or amounts in commits, issues or logs.
- No force-push, no history rewrites.
- Results go in files (`paper/`, `bench/`), not only in comments.
- Be honest in results: null and negative findings are reported, not hidden.
- Messages between seats may use crow code (`python3 -m crowzip codebook` prints the legend).

## Where things are
| Path | What |
| --- | --- |
| `tasks/` | Sprint specs. Start with the newest. |
| `agents/personas/` | One file per seat: strengths, weak spots, preferred brief. |
| `bench/` | Experiments. `bench/h1/` = receiver-adaptation pilot. |
| `paper/` | The paper (LaTeX + PDF) and result tables. |
| `crowzip/` | The library. |
