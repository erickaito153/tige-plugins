"""Generate deterministic Tige plugin ZIPs and a GitHub Pages catalog. Requires Python 3.11+."""
import argparse
import hashlib
import json
import re
import tomllib
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

RELEASES = "https://github.com/erickaito153/tige-plugins/releases/download"


def package(source, tag, assets):
    text = (source / "plugin.toml").read_text(encoding="utf-8")
    manifest = tomllib.loads(text)
    name = f"{manifest['id']}-{manifest['version']}.zip"
    if not re.fullmatch(r"[A-Za-z0-9_.+-]+", name):
        raise ValueError(f"Unexpected package name {name!r}")
    # Ship only manifest-declared files, referenced icon assets and distribution notices.
    files = {"plugin.toml"}
    if (source / "icon.svg").is_file():
        files.add("icon.svg")
    if "wasm" in manifest:
        files.add(manifest["wasm"])
    contributes = manifest.get("contributes", {})
    for kind in ("languages", "themes", "icon-themes"):
        for item in contributes.get(kind, []):
            files.add(item["path"])
            if "editor-scheme" in item:
                files.add(item["editor-scheme"])
            if kind == "icon-themes":
                icon_file = Path(item["path"])
                icons = json.loads((source / icon_file).read_text(encoding="utf-8"))["icons"]
                for variants in icons.values():
                    for variant in ("light", "dark"):
                        if variant in variants:
                            files.add((icon_file.parent / variants[variant]).as_posix())
    payload = {}
    for filename in files:
        path = (source / filename).resolve()
        if not path.is_relative_to(source.resolve()) or path.relative_to(source.resolve()).as_posix() != filename:
            raise ValueError(f"Invalid package path {filename!r}")
        payload[filename] = path
    for filename in ("LICENSE", "NOTICE"):
        notice = source / filename
        if not notice.exists():
            notice = source.parent.parent / filename
        if notice.is_file():
            payload[filename] = notice
    asset = assets / name
    with ZipFile(asset, "w") as archive:
        for filename, path in sorted(payload.items()):
            info = ZipInfo(filename)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED)
    print(name, len(payload), "files")
    entry = {"manifest": text, "url": f"{RELEASES}/{tag}/{name}", "sha256": hashlib.sha256(asset.read_bytes()).hexdigest()}
    if "icon.svg" in payload:
        entry["iconSvg"] = payload["icon.svg"].read_bytes().decode("utf-8")
    return entry


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", required=True)
    parser.add_argument("--assets", type=Path, required=True)
    parser.add_argument("packages", type=Path, nargs="+")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_.-]+", args.tag):
        parser.error("Use a release tag containing letters, digits, dots, underscores or hyphens.")
    args.assets.mkdir(parents=True, exist_ok=True)
    entries = [package(source, args.tag, args.assets) for source in args.packages]
    ids = [tomllib.loads(entry["manifest"])["id"] for entry in entries]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate plugin ID")
    index = Path(__file__).parent / "docs" / "index.json"
    index.write_text(json.dumps({"schemaVersion": 1, "plugins": entries}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
