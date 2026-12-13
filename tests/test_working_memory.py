import pytest

from agent_working_memory import WorkingMemory, estimate_tokens
from agent_working_memory.cli import main


def test_token_estimate():
    assert estimate_tokens("hello, world") == 3


def test_evicts_oldest_unpinned():
    mem = WorkingMemory(max_tokens=5)
    mem.add("user", "one two three")
    mem.add("user", "four five six")
    assert mem.token_count <= 5
    assert mem.items[0].content == "four five six"


def test_pinned_survives():
    mem = WorkingMemory(max_tokens=5)
    mem.pin_fact("always this fact")
    mem.add("user", "one two three four")
    contents = [i.content for i in mem.items]
    assert "always this fact" in contents


def test_oversized_item_rejected():
    with pytest.raises(ValueError):
        WorkingMemory(max_tokens=2).add("user", "one two three")


def test_consolidate():
    mem = WorkingMemory(max_tokens=1000)
    for i in range(5):
        mem.add("user", f"message number {i}")
    removed = mem.consolidate(max_unpinned=2)
    assert removed == 3
    assert any(i.role == "summary" for i in mem.items)


def test_cli(capsys):
    assert main(["user=hello there", "--json"]) == 0
    assert '"token_count": 2' in capsys.readouterr().out
