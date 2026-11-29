# crowzip v1.0.0

First standalone release of the Crow code research artifact. crowzip encodes agent handoffs with a shared, tokenizer-aware codebook and expands them back into terse English.

- Includes the Python CLI, committed codebook, MIT license and tests.
- Includes the 96-message benchmark, recorded fidelity scores and reproduction scripts.
- On 96 messages, mean per-message worst-of-three token cost fell 9.8% [95% CI 8.0, 11.7]. See the linked paper for fidelity controls, sample composition and limitations.

Install from the release checkout with `python -m pip install .`. Run `crowzip --help` to explore the CLI. Software DOI pending.
