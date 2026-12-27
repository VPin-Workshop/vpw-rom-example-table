"""Basic sanity checks for the VPX pack in table/. Run: python tools/validate_pack.py"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACK = ROOT / "table"
MAX_BYTES = 50 * 1024 * 1024
FORBIDDEN = {".vpx", ".vpz", ".ini", ".zip"}

errors = []

manifest = PACK / "manifest.json"
if not manifest.is_file():
    errors.append("table/manifest.json is missing")
else:
    data = json.loads(manifest.read_text(encoding="utf-8"))
    if data.get("file_format") != "vpinball-pack":
        errors.append("manifest.json: file_format is not 'vpinball-pack'")

for required in ("table.json", "script.vbs"):
    if not (PACK / required).is_file():
        errors.append(f"table/{required} is missing")

for path in sorted(ROOT.rglob("*")):
    if ".git" in path.relative_to(ROOT).parts or not path.is_file():
        continue
    rel = path.relative_to(ROOT).as_posix()
    if path.stat().st_size > MAX_BYTES:
        errors.append(f"{rel}: larger than 50 MB")
    if path.suffix.lower() in FORBIDDEN:
        errors.append(f"{rel}: {path.suffix} files must not be committed")
    if path.suffix.lower() == ".json" and rel.startswith("table/"):
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            errors.append(f"{rel}: invalid JSON ({exc})")

if errors:
    print("Pack validation failed:")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
print("Pack validation passed.")
