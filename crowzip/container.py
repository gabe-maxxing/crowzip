""".crow container: pack / unpack / info.  Spec: docs/FORMAT.md

Layout (little-endian):
  0   4  magic b"CROW"
  4   1  format version (1)
  5   1  flags  bit0 = body zlib-compressed, bit1 = persona set, bit2 = prompt profile set
  6   4  header length H
  10  H  header, UTF-8 JSON
  ..  N  body (entries concatenated in header order, zlib if bit0)
  end 4  CRC32 of every byte before it

Entries are lossless ("raw") by default. "crow" entries hold crow code (lossy, opt-in with
--crow) and are expanded with core.decode on unpack. Unpacking never executes file content.
"""
import hashlib
import json
import os
import struct
import time
import zlib

from . import __version__, core

MAGIC = b"CROW"
VERSION = 1
F_ZLIB, F_PERSONA, F_PROFILE = 1, 2, 4
MAX_HEADER = 16 << 20
MAX_UNPACKED = 2 << 30  # refuse archives that claim more than 2 GiB


class CrowError(ValueError):
    pass


def _codebook_sha():
    try:
        with open(core.DEFAULT_BOOK, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()
    except OSError:
        return None


def _collect(paths):
    """Yield (archive_name, filesystem_path) for files and directories, sorted, relative."""
    out = []
    for p in paths:
        p = os.path.normpath(p)
        if os.path.isdir(p):
            base = os.path.basename(os.path.abspath(p))
            for root, dirs, files in os.walk(p):
                dirs.sort()
                for fn in sorted(files):
                    full = os.path.join(root, fn)
                    rel = os.path.relpath(full, p).replace(os.sep, "/")
                    out.append((f"{base}/{rel}", full))
        elif os.path.isfile(p):
            out.append((os.path.basename(p), p))
        else:
            raise CrowError(f"not found: {p}")
    return out


def pack_bytes(entries, persona=None, profile=None, compress=True):
    """entries: list of (name, bytes, mode) with mode 'raw' or 'crow'. Returns .crow bytes."""
    meta, chunks = [], []
    for name, data, mode in entries:
        if mode == "crow":
            data = core.encode(data.decode("utf-8")).encode("utf-8")
        meta.append({"path": name, "mode": mode, "size": len(data),
                     "sha256": hashlib.sha256(data).hexdigest()})
        chunks.append(data)
    body = b"".join(chunks)
    if compress:
        body = zlib.compress(body, 9)
    header = {
        "crowzip": __version__,
        "created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "codebook_sha256": _codebook_sha(),
        "persona": persona,
        "prompt_profile": profile,
        "entries": meta,
    }
    h = json.dumps(header, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    flags = (F_ZLIB if compress else 0) | (F_PERSONA if persona else 0) | (F_PROFILE if profile else 0)
    blob = MAGIC + struct.pack("<BBI", VERSION, flags, len(h)) + h + body
    return blob + struct.pack("<I", zlib.crc32(blob) & 0xFFFFFFFF)


def pack(paths, out, persona=None, profile=None, crow_text=False):
    entries = []
    for name, full in _collect(paths):
        with open(full, "rb") as f:
            data = f.read()
        mode = "raw"
        if crow_text:
            try:
                data.decode("utf-8")
                mode = "crow"
            except UnicodeDecodeError:
                pass
        entries.append((name, data, mode))
    blob = pack_bytes(entries, persona, profile)
    with open(out, "wb") as f:
        f.write(blob)
    return len(entries), len(blob)


def read(blob):
    """Parse and verify. Returns (header dict, list of (meta, bytes))."""
    if len(blob) < 14 or blob[:4] != MAGIC:
        raise CrowError("not a .crow file (bad magic)")
    version, flags, hlen = struct.unpack("<BBI", blob[4:10])
    if version != VERSION:
        raise CrowError(f"unsupported .crow version {version} (this crowzip reads {VERSION})")
    (crc,) = struct.unpack("<I", blob[-4:])
    if zlib.crc32(blob[:-4]) & 0xFFFFFFFF != crc:
        raise CrowError("corrupt .crow file (CRC mismatch)")
    if hlen > MAX_HEADER or 10 + hlen > len(blob) - 4:
        raise CrowError("corrupt .crow file (bad header length)")
    header = json.loads(blob[10:10 + hlen].decode("utf-8"))
    body = blob[10 + hlen:-4]
    total = sum(e["size"] for e in header.get("entries", []))
    if total > MAX_UNPACKED:
        raise CrowError("archive claims more than 2 GiB, refusing")
    if flags & F_ZLIB:
        d = zlib.decompressobj()
        body = d.decompress(body, total + 1)
    if len(body) != total:
        raise CrowError("corrupt .crow file (body size mismatch)")
    files, off = [], 0
    for e in header["entries"]:
        data = body[off:off + e["size"]]
        off += e["size"]
        if hashlib.sha256(data).hexdigest() != e["sha256"]:
            raise CrowError(f"corrupt entry {e['path']} (sha256 mismatch)")
        files.append((e, data))
    return header, files


def _safe_target(dest, name):
    if name.startswith(("/", "\\")) or ":" in name.split("/")[0]:
        raise CrowError(f"refusing absolute path in archive: {name}")
    parts = name.split("/")
    if any(p in ("", ".", "..") for p in parts):
        raise CrowError(f"refusing unsafe path in archive: {name}")
    target = os.path.abspath(os.path.join(dest, *parts))
    root = os.path.abspath(dest)
    if os.path.commonpath([root, target]) != root:
        raise CrowError(f"refusing path outside destination: {name}")
    return target


def unpack(path, dest=".", persona=None):
    with open(path, "rb") as f:
        header, files = read(f.read())
    written = []
    for e, data in files:
        target = _safe_target(dest, e["path"])
        if e["mode"] == "crow":
            # deterministic expansion; the persona is kept in the header for adaptive decoders
            data = core.decode(data.decode("utf-8")).encode("utf-8")
        os.makedirs(os.path.dirname(target) or ".", exist_ok=True)
        with open(target, "wb") as f:
            f.write(data)
        written.append(target)
    return header, written


def info(path):
    with open(path, "rb") as f:
        blob = f.read()
    header, _ = read(blob)
    version, flags, _ = struct.unpack("<BBI", blob[4:10])
    raw = sum(e["size"] for e in header["entries"])
    lines = [
        f"format      .crow v{version}  ({len(blob)} bytes on disk, {raw} bytes inside)",
        f"made by     crowzip {header.get('crowzip')}  at {header.get('created')}",
        f"persona     {header.get('persona') or '-'}",
        f"profile     {header.get('prompt_profile') or '-'}",
        f"codebook    {(header.get('codebook_sha256') or '-')[:16]}",
        f"compressed  {'zlib' if flags & F_ZLIB else 'no'}",
        f"entries     {len(header['entries'])}",
    ]
    lines += [f"  {e['mode']:4s} {e['size']:>10d}  {e['path']}" for e in header["entries"]]
    return "\n".join(lines)
