from __future__ import annotations

import json
from pathlib import Path


KERNELSPEC = {
    "display_name": "Python 3",
    "language": "python",
    "name": "python3",
}


def main() -> None:
    root = Path("src")
    paths = sorted(root.rglob("*.ipynb"))
    if not paths:
        raise SystemExit("No notebooks found under src/.")

    changed = 0
    for p in paths:
        nb = json.loads(p.read_text(encoding="utf-8"))
        md = nb.setdefault("metadata", {})

        before = json.dumps(md, sort_keys=True)

        # Quarto expects a Jupyter kernelspec when executing notebooks.
        md.setdefault("kernelspec", dict(KERNELSPEC))

        # Keep language_info minimal but present.
        md.setdefault("language_info", {"name": "python"})
        if isinstance(md.get("language_info"), dict) and "name" not in md["language_info"]:
            md["language_info"]["name"] = "python"

        after = json.dumps(md, sort_keys=True)
        if before != after:
            p.write_text(json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            changed += 1

    print(f"Updated kernelspec metadata in {changed}/{len(paths)} notebooks.")


if __name__ == "__main__":
    main()

