"""Longest contiguous-erasure chains in canonical binary dictionaries.

Vertices are positive integer *values*.  Erasing a block must leave exactly
the canonical representation of another vertex, without trimming zeros.
Duplicate ways to obtain the same adjacent pair count only once.
"""
from dataclasses import dataclass
from typing import Iterable


@dataclass(frozen=True)
class Certificate:
    """An optimal chain and checked local data for its exact multiplicity.

    Rows are (value, longest length starting there, number attaining it).
    """
    chain: tuple[int, ...]
    multiplicity: int
    rows: tuple[tuple[int, int, int], ...]


def _valid(x: int) -> None:
    if type(x) is not int:
        raise TypeError("values and widths must be integers, not booleans")
    if x <= 0:
        raise ValueError("values and widths must be positive")


def erasures(x: int, width: int = 2) -> tuple[int, ...]:
    """Return distinct positive canonical children, in numeric order."""
    _valid(x)
    _valid(width)
    length = x.bit_length() - width
    if length <= 0:
        return ()
    children = set()
    for suffix in range(length + 1):
        y = ((x >> (suffix + width)) << suffix) | (x & ((1 << suffix) - 1))
        if y.bit_length() == length:
            children.add(y)
    return tuple(sorted(children))


def longest(values: Iterable[int], width: int = 2) -> Certificate:
    """Compute the lexicographically first longest chain and the total count."""
    _valid(width)
    nodes = set()
    for x in values:
        _valid(x)
        nodes.add(x)
    if not nodes:
        return Certificate((), 0, ())
    data = {}
    next_node = {}
    for x in sorted(nodes):
        children = [y for y in erasures(x, width) if y in data]
        best = max((data[y][0] for y in children), default=0)
        if best:
            chosen = [y for y in children if data[y][0] == best]
            next_node[x] = chosen[0]
            count = sum(data[y][1] for y in chosen)
        else:
            count = 1
        data[x] = best+1, count
    height = max(h for h, c in data.values())
    roots = [x for x, (h, c) in data.items() if h == height]
    chain = [roots[0]]
    while chain[-1] in next_node:
        chain.append(next_node[chain[-1]])
    rows = tuple((x, h, c) for x, (h, c) in data.items())
    return Certificate(tuple(chain), sum(data[x][1] for x in roots), rows)


def verify(values: Iterable[int], cert: Certificate, width: int = 2) -> bool:
    """Independently check all rows via string splices, including tie breaks.

    Bad dictionary entries or widths raise an exception as in longest();
    malformed certificates return False.
    """
    _valid(width)
    words = {}
    for x in values:
        _valid(x)
        words[format(x, "b")] = x
    if (type(cert) is not Certificate or type(cert.chain) is not tuple or
            type(cert.rows) is not tuple or type(cert.multiplicity) is not int or
            any(type(x) is not int for x in cert.chain) or
            len(cert.rows) != len(words)):
        return False
    if not words:
        return cert == Certificate((), 0, ())
    score, successors = {}, {}
    for row, x in zip(cert.rows, sorted(words.values())):
        if (type(row) is not tuple or len(row) != 3 or
                any(type(v) is not int for v in row) or row[0] != x):
            return False
        s = format(x, "b")
        candidates = {s[:i]+s[i+width:] for i in range(len(s)-width+1)}
        children = [words[s] for s in candidates if s in words]
        top = max((score[y][0] for y in children), default=0)
        winners = [y for y in children if score[y][0] == top]
        mass = sum(score[y][1] for y in winners) if winners else 1
        if (top+1, mass) != row[1:]:
            return False
        score[x] = row[1:]
        if winners:
            successors[x] = min(winners)
    height = max(h for h, _ in score.values())
    roots = [x for x in score if score[x][0] == height]
    if len(cert.chain) != height or cert.chain[0] != min(roots):
        return False
    if cert.multiplicity != sum(score[x][1] for x in roots):
        return False
    return all(successors.get(x) == y for x, y in zip(cert.chain, cert.chain[1:]))
