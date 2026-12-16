# word-erasure-dag

Find the longest chain in a finite dictionary of positive binary integers
when each move erases exactly one block of consecutive bits. The representation
left after a move must be canonical: deleting the leading `10` of `1001`
leaves `01`, not `1`. Intermediate values must also belong to the dictionary.

Python 3.10+, standard library only. Copy `word_erasure.py` next to your code.

```pycon
>>> from word_erasure import erasures, longest, verify
>>> erasures(9)
(2, 3)
>>> words = [2, 3, 9, 9]
>>> result = longest(words)
>>> result.chain, result.multiplicity
((9, 2), 2)
>>> verify(words, result)
True
>>> longest([1, 3, 7, 15], width=1).chain
(15, 7, 3, 1)

```

Input order and repetitions do not matter. Paths are sequences of values:
all three ways to delete two bits from `1111` give the same successor.
The result includes the lexicographically first maximizing path, the exact
number of maximizing paths, and one row per vertex with the best length and
multiplicity there. The empty dictionary yields no path and a count of zero.
Non-positive values or widths and non-integers (including booleans) are rejected.

Every child is smaller, so processing values in ascending order gives all
needed suffix scores without recursion. With N words of at most B bits,
the solver examines at most N(B+1) candidate splices, plus sorting inputs
and children. Large integer arithmetic and exact path-count additions incur
their usual bit costs. The checker reconstructs children with string splices
instead of shifts and tests every row, tie break and count independently.

Run `python -m unittest -q` and `python -m doctest README.md`. Tests include
3,000 seeded comparisons with explicit path enumeration. MIT licensed.
