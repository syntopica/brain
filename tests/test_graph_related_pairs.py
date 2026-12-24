"""Related-pair ranking without implicit module-root configuration."""

import random
from itertools import combinations

from tools.graph.pair_score import TYPE_AFFINITY, pair_score
from tools.graph.related_pairs import related_pairs


def _scored(page_id: str, sources: set[str], page_type: str = "topic") -> dict[str, object]:
    return {"id": page_id, "sources": sources, "type": page_type}


def test_an_already_linked_pair_is_never_suggested() -> None:
    pages = {"a": _scored("a", {"s"}), "b": _scored("b", {"s"})}
    assert related_pairs(pages, {"a": {"b"}, "b": {"a"}}) == []


def test_sharing_only_a_type_is_not_a_reason_to_link() -> None:
    """Every pair of topic pages shares a type, so the floor is exclusive."""
    pages = {"a": _scored("a", {"s1"}), "b": _scored("b", {"s2"})}
    assert related_pairs(pages, {"a": set(), "b": set()}) == []


def test_a_shared_source_makes_an_unlinked_pair() -> None:
    pages = {"a": _scored("a", {"s"}), "b": _scored("b", {"s"})}
    pairs = related_pairs(pages, {"a": set(), "b": set()})
    assert [(left, right) for _, left, right in pairs] == [("a", "b")]


def test_pairs_come_back_highest_first_then_alphabetically() -> None:
    pages = {
        "a": _scored("a", {"s"}),
        "b": _scored("b", {"s"}),
        "c": _scored("c", {"s"}),
        "z": _scored("z", set(), page_type="project"),
    }
    neighbours: dict[str, set[str]] = {"a": set(), "b": set(), "c": set(), "z": set()}
    pairs = related_pairs(pages, neighbours)
    assert [(left, right) for _, left, right in pairs] == [("a", "b"), ("a", "c"), ("b", "c")]
    assert [round(score, 6) for score, _, _ in pairs] == [5.0, 5.0, 5.0]


def test_each_pair_is_reported_once() -> None:
    pages = {"a": _scored("a", {"s"}), "b": _scored("b", {"s"})}
    pairs = related_pairs(pages, {"a": set(), "b": set()})
    assert len(pairs) == 1


def test_the_result_is_the_one_scoring_every_pair_gives() -> None:
    generator = random.Random(5)
    ids = [f"p{number:02}" for number in range(40)]
    for _ in range(20):
        pages = {
            page_id: _scored(
                page_id,
                {f"s{generator.randrange(60)}" for _ in range(2)},
                generator.choice(["topic", "project"]),
            )
            for page_id in generator.sample(ids, len(ids))
        }
        neighbours: dict[str, set[str]] = {page_id: set() for page_id in ids}
        for _ in range(50):
            left, right = generator.sample(ids, 2)
            neighbours[left].add(right)
            neighbours[right].add(left)
        every = [
            (score, left, right)
            for left, right in combinations(ids, 2)
            if right not in neighbours[left]
            and (score := pair_score(pages[left], pages[right], neighbours)) > TYPE_AFFINITY
        ]
        assert every
        assert related_pairs(pages, neighbours) == sorted(every, key=lambda p: (-p[0], p[1], p[2]))
