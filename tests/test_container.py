import os
import struct
import pytest
from crowzip import container
from crowzip.cli import main


def test_roundtrip_dir(tmp_path):
    src = tmp_path / "brain"
    (src / "sub").mkdir(parents=True)
    (src / "a.txt").write_text("Task 7 is done: tests green.")
    (src / "sub" / "b.bin").write_bytes(bytes(range(256)) * 10)
    out = tmp_path / "brain.crow"
    assert main([ "pack", str(src), "-o", str(out), "--persona", "deepseek"]) == 0
    assert out.read_bytes()[:4] == b"CROW"
    dest = tmp_path / "out"
    assert main(["unpack", str(out), "-o", str(dest)]) == 0
    assert (dest / "brain" / "a.txt").read_text() == "Task 7 is done: tests green."
    assert (dest / "brain" / "sub" / "b.bin").read_bytes() == bytes(range(256)) * 10
    assert "deepseek" in container.info(str(out))


def test_crow_mode_is_smaller_text(tmp_path):
    f = tmp_path / "msg.txt"
    f.write_text("Task 7 is done: Whitney now runs on Ubuntu, pull request merged, tests green.")
    out = tmp_path / "m.crow"
    container.pack([str(f)], str(out), crow_text=True)
    header, files = container.read(out.read_bytes())
    assert header["entries"][0]["mode"] == "crow"
    assert len(files[0][1]) < len(f.read_bytes())


def _blob(tmp_path):
    f = tmp_path / "x.txt"
    f.write_text("hello")
    return container.pack_bytes([("x.txt", b"hello", "raw")])


def test_bad_magic(tmp_path):
    with pytest.raises(container.CrowError, match="magic"):
        container.read(b"NOPE" + _blob(tmp_path)[4:])


def test_bad_crc(tmp_path):
    b = bytearray(_blob(tmp_path))
    b[-6] ^= 0xFF
    with pytest.raises(container.CrowError, match="CRC"):
        container.read(bytes(b))


def test_unknown_version(tmp_path):
    import zlib
    b = bytearray(_blob(tmp_path)[:-4])
    b[4] = 99
    b += struct.pack("<I", zlib.crc32(bytes(b)) & 0xFFFFFFFF)
    with pytest.raises(container.CrowError, match="version 99"):
        container.read(bytes(b))


@pytest.mark.parametrize("name", ["../evil.txt", "/etc/evil", "a/../../evil", "C:/evil"])
def test_path_traversal_refused(tmp_path, name):
    blob = container.pack_bytes([(name, b"x", "raw")])
    p = tmp_path / "evil.crow"
    p.write_bytes(blob)
    with pytest.raises(container.CrowError):
        container.unpack(str(p), str(tmp_path / "dest"))
    assert not (tmp_path / "evil.txt").exists()
