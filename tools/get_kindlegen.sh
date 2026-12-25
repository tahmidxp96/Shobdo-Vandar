#!/bin/bash
# Puts Amazon's kindlegen compiler in .kindlegen/, where kindle_dictionary_builder.py finds it. For a Mac.
# It comes out of Amazon's Kindle Previewer installer, which is unpacked and not installed, so no password is needed.
set -euo pipefail

target="$(cd "$(dirname "$0")/.." && pwd)/.kindlegen"
if [ -x "$target/kindlegen" ]; then
  echo "kindlegen is already in $target"
  exit 0
fi
if [ "$(uname -m)" = arm64 ] && ! arch -x86_64 /usr/bin/true 2>/dev/null; then
  echo "kindlegen is an Intel program and needs Rosetta. Install it with: softwareupdate --install-rosetta" >&2
  exit 1
fi

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
curl -fL --retry 3 "https://d2bzeorukaqrvt.cloudfront.net/KindlePreviewerInstaller.pkg" -o "$work/previewer.pkg"
pkgutil --check-signature "$work/previewer.pkg" | tee "$work/signature"
grep -qi "Developer ID Installer: .*\(Amazon\|AMZN\)" "$work/signature" || { echo "The installer is not signed by Amazon" >&2; exit 1; }
pkgutil --expand-full "$work/previewer.pkg" "$work/previewer"
found="$(find "$work/previewer" -type f -name kindlegen | head -n 1)"
[ -n "$found" ] || { echo "The installer holds no kindlegen" >&2; exit 1; }
mkdir -p "$target"
cp "$found" "$target/kindlegen"
echo "kindlegen is now in $target"
