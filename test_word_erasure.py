import random
import unittest
from dataclasses import replace
from word_erasure import Certificate, erasures, longest, verify


def brute(values, width):
    words = {bin(x)[2:]: x for x in values}
    def paths(s):
        yield (words[s],)
        for t in {s[:j]+s[j+width:] for j in range(len(s)-width+1)} & words.keys():
            for tail in paths(t):
                yield (words[s],) + tail
    allpaths = [p for s in words for p in paths(s)]
    h = max(map(len, allpaths), default=0)
    winners = [p for p in allpaths if len(p) == h]
    return min(winners, default=()), len(winners)


class Check(unittest.TestCase):
    def test_canonical(self):
        self.assertEqual(erasures(0b1001), (2, 3))
        self.assertEqual(erasures(15), (3,))
        self.assertEqual(erasures(1, 1), ())
        self.assertEqual(erasures(9, 10**40), ())

    def test_oracle(self):
        rng = random.Random(4057)
        for i in range(3000):
            a = [rng.randint(1, 2**rng.randint(1,10)) for _ in range(rng.randrange(22))]
            width = 1+i%5
            cert = longest(iter(a), width)
            self.assertEqual((cert.chain, cert.multiplicity), brute(a, width))
            self.assertTrue(verify(iter(a), cert, width))
            self.assertEqual(longest(reversed(a), width), cert)

    def test_tamper(self):
        a = [3, 2, 9, 3]
        c = longest(a)
        self.assertTrue(verify(a,c))
        for bad in (replace(c, multiplicity=1), replace(c, chain=(9,3)),
                    replace(c, rows=((2,1,1),(3,1,1),(9,2,3))),
                    replace(c, rows=c.rows[:-1]), replace(c, rows=((2,1,True),)+c.rows[1:]),
                    replace(c, chain=(9,True)), replace(c, rows=(1,2,3)), None):
            self.assertFalse(verify(a,bad))

    def test_empty_and_unlinked(self):
        self.assertEqual(longest([]), Certificate((),0,()))
        self.assertTrue(verify([],longest([])))
        self.assertEqual(longest([3,2,2]).multiplicity, 2)

    def test_invalid(self):
        for bad, exc in ((True,TypeError),(0,ValueError),(-1,ValueError),("10",TypeError)):
            with self.assertRaises(exc):
                longest([1,bad])
            with self.assertRaises(exc):
                longest([],bad)
            with self.assertRaises(exc):
                verify([bad],longest([]))

if __name__ == '__main__':
    unittest.main()
