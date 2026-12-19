"""Build a distributable .okscript archive for the AutoBidAuction plugin."""

from __future__ import annotations

import argparse
import json
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
PLUGIN_DIR = ROOT_DIR / "plugin"
DEFAULT_OUTPUT = ROOT_DIR / "dist" / "auto_bid_auction.okscript"


def normalize_version(raw: str) -> str:
    value = raw.strip()
    if value.startswith(("v", "V")) and len(value) > 1 and value[1].isdigit():
        value = value[1:]
    if not value:
        raise ValueError("Version string must not be empty")
    return value


def collect_plugin_files(plugin_dir: Path) -> list[tuple[Path, str]]:
    files: list[tuple[Path, str]] = []
    entry_file = plugin_dir / "AutoBidAuctionTask.py"
    if not entry_file.is_file():
        raise FileNotFoundError(f"Missing plugin entry module: {entry_file}")
    files.append((entry_file, "AutoBidAuctionTask.py"))

    auction_dir = plugin_dir / "auction"
    if not auction_dir.is_dir():
        raise FileNotFoundError(f"Missing plugin subpackage: {auction_dir}")
    for path in sorted(auction_dir.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        rel_posix = path.relative_to(plugin_dir).as_posix()
        files.append((path, rel_posix))
    return files


def build_plugin(
    plugin_dir: Path = PLUGIN_DIR,
    output_path: Path = DEFAULT_OUTPUT,
    version: str | None = None,
) -> Path:
    manifest_path = plugin_dir / "manifest.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing manifest: {manifest_path}")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if version is not None:
        manifest["version"] = normalize_version(version)

    files = collect_plugin_files(plugin_dir)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("manifest.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
        for src, arcname in files:
            zf.write(src, arcname)

    return output_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Package auto_bid_auction.okscript")
    parser.add_argument("--version", help="Override manifest version (leading 'v' is stripped)")
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Output .okscript archive path",
    )
    args = parser.parse_args(argv)
    out = build_plugin(PLUGIN_DIR, args.output, version=args.version)
    print(f"Built plugin archive: {out} ({out.stat().st_size} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
