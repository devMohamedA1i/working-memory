"""Sliding-window working memory with pinned facts."""

from __future__ import annotations

import re
from dataclasses import dataclass

_TOKEN = re.compile(r"\w+|[^\w\s]")


def estimate_tokens(text):
    return len(_TOKEN.findall(text or ""))


@dataclass(frozen=True, slots=True)
class MemoryItem:
    role: str
    content: str
    pinned: bool = False
    tokens: int = 0

    def __post_init__(self):
        if not self.tokens:
            object.__setattr__(self, "tokens", estimate_tokens(self.content))

    def to_dict(self):
        return {
            "role": self.role,
            "content": self.content,
            "pinned": self.pinned,
            "tokens": self.tokens,
        }


class WorkingMemory:
    def __init__(self, max_tokens=4000):
        if max_tokens < 1:
            raise ValueError("max_tokens must be positive")
        self.max_tokens = int(max_tokens)
        self._items: list[MemoryItem] = []

    def add(self, role, content, pinned=False):
        item = MemoryItem(role, content, pinned)
        if item.tokens > self.max_tokens:
            raise ValueError("single item exceeds the memory token budget")
        self._items.append(item)
        self._evict()
        return item

    def pin_fact(self, content, role="fact"):
        return self.add(role, content, pinned=True)

    def _evict(self):
        while sum(i.tokens for i in self._items) > self.max_tokens:
            for index, item in enumerate(self._items):
                if not item.pinned:
                    del self._items[index]
                    break
            else:
                break

    @property
    def token_count(self):
        return sum(i.tokens for i in self._items)

    @property
    def items(self):
        return list(self._items)

    def messages(self):
        return [{"role": i.role, "content": i.content, "pinned": i.pinned} for i in self._items]

    def context(self, separator="\n"):
        return separator.join(i.content for i in self._items)

    def consolidate(self, max_unpinned=20):
        unpinned = [i for i in self._items if not i.pinned]
        if len(unpinned) <= max_unpinned:
            return 0
        summary = "Summary: " + " ".join(
            i.content for i in unpinned[: len(unpinned) - max_unpinned]
        )
        kept_pinned = [i for i in self._items if i.pinned]
        kept_recent = unpinned[-(int(max_unpinned)) :] if max_unpinned else []
        summary_item = MemoryItem("summary", summary)
        self._items = kept_pinned + [summary_item] + kept_recent
        self._evict()
        return len(unpinned) - len(kept_recent)

    def clear_unpinned(self):
        removed = sum(1 for i in self._items if not i.pinned)
        self._items = [i for i in self._items if i.pinned]
        return removed
