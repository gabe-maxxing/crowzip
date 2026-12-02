#!/bin/sh
# crowzip installer for macOS and Linux: downloads the release binary and checks its SHA256.
# Usage: curl -fsSL https://raw.githubusercontent.com/gabe-maxxing/crowzip/main/scripts/install.sh | sh
set -eu
REPO="gabe-maxxing/crowzip"
DEST="${CROWZIP_INSTALL_DIR:-$HOME/.local/bin}"
case "$(uname -s)" in Darwin) os=macos ;; Linux) os=linux ;; *) echo "unsupported OS, use: uv tool install crowzip" >&2; exit 1 ;; esac
case "$(uname -m)" in arm64|aarch64) arch=arm64 ;; x86_64|amd64) arch=x86_64 ;; *) echo "unsupported CPU" >&2; exit 1 ;; esac
name="crowzip-$os-$arch"
base="https://github.com/$REPO/releases/latest/download"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT
echo "downloading $name ..."
curl -fsSL "$base/$name" -o "$tmp/$name"
curl -fsSL "$base/SHA256SUMS" -o "$tmp/SHA256SUMS"
( cd "$tmp" && grep " $name\$" SHA256SUMS | (sha256sum -c - 2>/dev/null || shasum -a 256 -c -) ) >/dev/null || { echo "checksum failed" >&2; exit 1; }
mkdir -p "$DEST" && install -m 755 "$tmp/$name" "$DEST/crowzip"
echo "installed: $DEST/crowzip"
case ":$PATH:" in *":$DEST:"*) ;; *) echo "add to PATH: export PATH=\"$DEST:\$PATH\"" ;; esac
"$DEST/crowzip" --help >/dev/null && echo "try: crowzip pack <folder>"
