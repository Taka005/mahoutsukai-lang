
import json
import re
from pathlib import Path


ESCAPE = re.compile(
    r"\\u[dD][89aAbB][0-9a-fA-F]{2}\\u[dD][c-fC-F][0-9a-fA-F]{2}"
    r"|\\u[0-9a-fA-F]{4}|\\."
)


def readable(match):
    token = match.group()
    if not token.startswith(r"\u"):
        return token
    char = json.loads('"' + token + '"')
    if ord(char) < 32 or 0xD800 <= ord(char) <= 0xDFFF:
        return token
    return json.dumps(char, ensure_ascii=False)[1:-1]


def main():
    folder = Path(__file__).resolve().parent / "lang"
    paths = sorted(folder.glob("*.json"))
    changed = 0
    for path in paths:
        source = path.read_bytes().decode("utf-8")
        converted = ESCAPE.sub(readable, source)
        original = json.loads(source, object_pairs_hook=list)
        if json.loads(converted, object_pairs_hook=list) != original:
            raise ValueError(f"Conversion changed entries in {path.name}")
        if converted != source:
            path.write_bytes(converted.encode("utf-8"))
            changed += 1
    print(f"Converted {changed} of {len(paths)} locale files.")


if __name__ == "__main__":
    main()
