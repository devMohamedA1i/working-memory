"""CLI for agent-working-memory."""

from __future__ import annotations

import argparse
import json

from . import __version__
from .core import WorkingMemory


def build_parser():
    p = argparse.ArgumentParser(
        prog="agent-working-memory", description="Demo sliding-window agent memory."
    )
    p.add_argument("messages", nargs="+", help="messages to add as role=content")
    p.add_argument("--max-tokens", type=int, default=100)
    p.add_argument("--pin-first", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    memory = WorkingMemory(args.max_tokens)
    for index, raw in enumerate(args.messages):
        role, _, content = raw.partition("=")
        if not content:
            content, role = raw, "user"
        memory.add(role, content, pinned=args.pin_first and index == 0)
    payload = {"token_count": memory.token_count, "messages": memory.messages()}
    print(json.dumps(payload, indent=2) if args.json else memory.context())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
