"""Merge new lines into a language's teacher.json, keeping the file tidy.

    python tools/merge_texts.py da-DK new-lines.json

Keys already there are replaced; the file is written sorted, one key a line.
"""
import json
import sys
from os.path import dirname, join

ROOT = dirname(dirname(__file__))


def merge(lang: str, new: dict):
    path = join(ROOT, "locale", lang, "teacher.json")
    try:
        with open(path, encoding="utf-8") as f:
            texts = json.load(f)
    except FileNotFoundError:
        texts = {}
    texts.update(new)
    with open(path, "w", encoding="utf-8") as f:
        f.write("{\n")
        items = sorted(texts.items())
        for n, (k, v) in enumerate(items):
            f.write(f" {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}"
                    f"{',' if n < len(items) - 1 else ''}\n")
        f.write("}\n")


if __name__ == "__main__":
    with open(sys.argv[2], encoding="utf-8") as f:
        merge(sys.argv[1], json.load(f))
