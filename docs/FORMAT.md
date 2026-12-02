# The `.crow` file format · v1

A `.crow` file is a small, verifiable archive for AI-to-AI material. It is lossless by default;
text can opt in to crow code (smaller, lossy, expanded on unpack).

## Layout (little-endian)

| Offset | Size | Field |
|---|---|---|
| 0 | 4 | magic `CROW` (`43 52 4F 57`) |
| 4 | 1 | format version, `1` |
| 5 | 1 | flags: bit0 body is zlib, bit1 persona set, bit2 prompt profile set |
| 6 | 4 | header length `H` |
| 10 | `H` | header, UTF-8 JSON |
| 10+`H` | … | body: entries back to back in header order (zlib-compressed if bit0) |
| end−4 | 4 | CRC32 of every byte before it |

## Header

```json
{
  "crowzip": "0.2.0",
  "created": "2026-12-02T10:00:00Z",
  "codebook_sha256": "…",
  "persona": "deepseek",
  "prompt_profile": null,
  "entries": [{"path": "brain/a.txt", "mode": "raw", "size": 28, "sha256": "…"}]
}
```

- `mode`: `raw` = bytes as given; `crow` = crow-code text, expanded with the codebook on unpack.
- `codebook_sha256` names the codebook used, so a receiver knows which legend to load.
- `persona` / `prompt_profile` tell an adaptive decoder how to unzip for a given model or reader.

## Reader rules

1. Wrong magic, unknown version, CRC mismatch or a per-entry sha256 mismatch: refuse.
2. Paths are `/`-separated and relative. Absolute paths, drive letters, `.` and `..` are refused.
3. Archives that declare more than 2 GiB of content are refused.
4. Nothing in a `.crow` file is ever executed.

Recognise the format with `file(1)`: see `contrib/crow.magic`.
