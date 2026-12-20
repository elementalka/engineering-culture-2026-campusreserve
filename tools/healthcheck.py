"""Перевірити готовність CampusReserve за HTTP."""

import argparse
import json
import sys
from urllib.error import URLError
from urllib.request import urlopen


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", nargs="?", default="http://127.0.0.1:8000")
    args = parser.parse_args()
    try:
        with urlopen(args.base.rstrip("/") + "/health", timeout=3) as response:
            data = json.load(response)
        if data.get("status") == "ok":
            print(json.dumps(data, ensure_ascii=False))
            return 0
    except (OSError, URLError, ValueError, AttributeError) as error:
        print(f"Health check failed: {error}", file=sys.stderr)
        return 1
    print("Health check failed: status is not ok", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
