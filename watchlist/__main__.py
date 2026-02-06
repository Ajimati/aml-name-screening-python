"""Command line entry point: python -m watchlist ..."""
import argparse
import json
import sys

from . import screen_name


def _text(value):
    """'-' reads stdin, '@path' reads a file, anything else is used as given."""
    if value is None:
        return None
    if value == "-":
        return sys.stdin.read()
    if value.startswith("@"):
        with open(value[1:], encoding="utf-8", newline="") as fh:
            return fh.read()
    return value


def _json(value):
    return json.loads(value)


def main(argv=None):
    parser = argparse.ArgumentParser(prog="watchlist", description='AML name screening against a watchlist you provide')
    parser.add_argument('name')
    parser.add_argument('entries', type=_json, help='JSON array of entries: name, aliases, dob, list')
    parser.add_argument('threshold', type=float, nargs="?", default=0.88)
    parser.add_argument('dob', nargs="?", default=None)
    args = parser.parse_args(argv)

    result = screen_name(_text(args.name), args.entries, args.threshold, _text(args.dob))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
