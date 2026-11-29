# crowzip

**Compress a handoff for a team of LLMs with different tokenizers.** Crow code uses a small, readable vocabulary selected for the most expensive target tokenizer. On 96 inter-agent messages, crowzip saved **9.8%** of worst-of-three tokens per message on average.

[![Tests](https://github.com/gabe-maxxing/crowzip/actions/workflows/test.yml/badge.svg)](https://github.com/gabe-maxxing/crowzip/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](pyproject.toml)
[![DOI pending](https://img.shields.io/badge/DOI-pending-lightgrey.svg)](launch/CHECKLIST.md#zenodo)

[Read the paper](https://github.com/gabe-maxxing/gabe-maxxing/blob/main/paper/publish/Van-Langenhove-2026-zip-once-unzip-personally.pdf) · [Reproduce the results](#reproduce) · [Support the research](https://corvus.gent/support)

![A sender runs a message through schema normalization, codebook substitution and filler removal. Receivers can expand the compact message deterministically or pass the message and legend to a model.](assets/architecture.png)

The encoder normalizes task fields, applies a shared codebook and drops selected filler words. For each concept, it chooses the spelling that minimizes the maximum isolated-symbol token cost across `o200k_base`, `cl100k_base` and Qwen2.5. English wins ties. This is a per-symbol objective. The benchmark tokenizes complete messages, where boundaries and neighboring text can affect cost.

## Quickstart

Requires Python 3.9+. Token counting or rebuilding the codebook may download tokenizer files.

```sh
git clone https://github.com/gabe-maxxing/crowzip.git
cd crowzip
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e .
crowzip encode "Task 7 is done: Whitney now runs on Ubuntu, pull request merged, tests green. Next: Harrie repo. Risk: none."
crowzip decode "T7 done: Whitney runs on Ubuntu, PR merged, ✓. Next: Harrie repo. Risk: none."
crowzip codebook
crowzip count "Task 7 is done."
```

## Results from the paper

Table 7.1 excerpts. Cost is mean tokens per message across 96 observations. The last column averages the percentage change per message and has its own 95% bootstrap interval.

| Method | o200k | cl100k | Qwen 2.5 | DeepSeek V3 | Llama 3.2 | Gemma 2 | Worst of three | Change vs English |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| English | 25.4 | 26.1 | 27.2 | 27.2 | 26.1 | 27.3 | 27.4 | — |
| crowzip | 22.5 | 22.8 | 23.9 | 23.6 | 22.7 | 23.8 | 24.0 | −9.8% [−11.7, −8.0] |
| CJK symbols forced | 23.4 | 25.1 | 25.9 | 24.8 | 23.7 | 24.6 | 26.1 | −1.6% [−3.7, +0.3] |
| LLMLingua-2 (0.5) | 13.1 | 13.6 | 14.5 | 14.2 | 13.6 | 13.6 | 14.6 | −49.8% [−51.1, −48.5] |
| gzip+base64 | 89.6 | 93.6 | 95.4 | 92.6 | 93.4 | 87.7 | 95.4 | +381.9% [+352.6, +411.6] |

Table 7.2 excerpts. Phi-3.5-mini ratings from the 50-message fidelity pilot.

| Condition | Mean fidelity / 5 [95% CI] | Share scoring ≥4 |
| --- | --- | ---: |
| crowzip, deterministic decode | 4.50 [4.28, 4.70] | 84% |
| crowzip → Qwen2.5-1.5B | 4.20 [3.98, 4.41] | 80% |
| LLMLingua-2 (0.5) → Qwen2.5-1.5B | 3.64 [3.40, 3.88] | 54% |

The paired Phi difference was **+0.55 [0.29, 0.84]** across 49 valid pairs. Held-out tokenizer savings were **12.6–13.2%**, using ratios of means. The **187–207 token** legend paid back after **55–63 messages** per receiver without prompt caching (Table 7.3).

## Reproduce

```sh
python -m pip install pytest
python -m pytest -q tests
python bench/bench.py
python bench/fidelity_report.py
python bench/report.py
```

The repository includes the baseline LLMLingua-2 outputs and judge scores. For fresh runs, install with `python -m pip install -e '.[bench]'`, run `python bench/make_llmlingua.py`, and set `CROWZIP_MODELS` to the directory containing the three Q4_K_M GGUF files named in [the fidelity script](bench/fidelity.py). Run `bench/fidelity.py` once with `JUDGE=llama` and once with `JUDGE=phi`.

| Paper item | Input and generator |
| --- | --- |
| Table 4.1 · reference-message counts | Recorded in [bench results](paper/results.md). Recount each variant with `crowzip count` ([CLI](crowzip/cli.py)). |
| Figure 5.1 · seat models | [Persona data](https://github.com/gabe-maxxing/gabe-maxxing/tree/main/paper/personas) → [figure script](https://github.com/gabe-maxxing/gabe-maxxing/blob/main/paper/thesis/figures.py). |
| Table 7.1 and Figures 7.1–7.2 · token counts and ablations | [Messages](data/messages.csv) → [bench.py](bench/bench.py) → [tokens.csv](paper/tokens.csv) → figure script. |
| Figure 7.3 · candidate costs | [codebook.json](crowzip/codebook.json) → figure script. Rebuild with `crowzip codebook --rebuild`. |
| Table 7.2 and Figures 7.4–7.5 · fidelity and trade-off | [fidelity.py](bench/fidelity.py) → judge CSVs → [fidelity_report.py](bench/fidelity_report.py) and figure script. Figure 7.5 also uses token counts. |
| Table 7.3 and Figure 7.6 · legend break-even | Token counts and legend costs → [report.py](bench/report.py) / figure script. |
| Figure 7.7 · bytes and context tokens | `tokens.csv` → figure script. |

The [paper source and build instructions](https://github.com/gabe-maxxing/gabe-maxxing/tree/main/paper/thesis) use pinned measured inputs. Independent bootstrap runs can differ slightly in the final decimal. The standalone code comes from [profile PR #13](https://github.com/gabe-maxxing/gabe-maxxing/pull/13) at `9ea288c`. [Prior work and full benchmark details](paper/results.md).

The code retains the original [MIT license](LICENSE). The paper metadata lists CC BY 4.0 for the report. The included benchmark uses the prepared message CSV and recorded scores from the source PR.

## Limitations

The corpus comes from one operator and includes 70 commit subjects. The codebook was designed with the corpus in view. The pilot used small local models and one judge failed a control. Fidelity scores are model judgments. Dropping filler can lose nuance, so deterministic decode expands aliases into terse English. Receiver-specific adaptation and end-to-end task success are open research questions.

## Cite

Use [CITATION.cff](CITATION.cff) for software metadata. The corresponding report is Gabriel Van Langenhove (2026), *Zip once, unzip personally: a shared brain of heterogeneous LLM agents on zero hardware*. [Paper PDF](https://github.com/gabe-maxxing/gabe-maxxing/blob/main/paper/publish/Van-Langenhove-2026-zip-once-unzip-personally.pdf).

## Looking for a research home

I’m looking for a group that wants to test agent communication across models and measure which details survive compression. I’m also starting a research group around that question. **Who’s in?** DM me on [LinkedIn](https://www.linkedin.com/in/gabe-maxxing), find me on WeChat at `{WECHAT_ID}`, or email [hello@corvus.gent](mailto:hello@corvus.gent). [Support the work](https://corvus.gent/support).
