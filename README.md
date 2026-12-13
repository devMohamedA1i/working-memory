# agent-working-memory

Sliding-window plus pinned-fact context manager enforcing hard model token limits.
Written in Python for agentic AI systems and MCP servers, it runs locally and its test suite is fully testable offline.

## Problem

Agent context grows until prompts truncate silently. This manager evicts oldest unpinned messages first, preserves pinned facts, and summarizes overflow deterministically.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Demo eviction:

```bash
agent-working-memory "user=hello there" "assistant=general kenobi" --max-tokens 4 --json
```

3. Pin facts in code:

```python
memory.pin_fact("User prefers concise answers")
```

## Architecture

Items carry role/content/pinned/token estimate. When over budget, oldest unpinned items evict first; pinned items are never evicted by pressure. Consolidation folds older unpinned messages into one summary item.

## Usage

CLI flags: positional `messages` as `role=content`, `--max-tokens`, `--pin-first`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
