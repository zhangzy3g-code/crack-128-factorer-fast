#!/usr/bin/env python3
"""Fast prime factorization of up to 128 integers below 2**62.

Strategy
--------
1. Small factors are stripped in bulk: sieve the primes below 1000,
   form their primorial, and take one gcd(n, primorial).  Only the
   small primes actually dividing n then need to be divided out,
   each with its full multiplicity.
2. Primality is decided by deterministic Miller-Rabin, using the
   smallest base set known to be exact for the size of n, and the
   well-known seven-base set that is exact below 2**64.
3. Composite remainders are split with Pollard's rho in Brent's
   variant, batching the gcd computations.  Perfect squares are
   split directly through isqrt before rho is attempted.

Input comes from the single file in /input (<id>.in) when that
directory exists, and the answer is written to /output/<id>.out.
Without /input the program falls back to stdin/stdout, which is
handy for local testing.  Repeated inputs are cached.
"""

import os
import sys
from math import gcd, isqrt


def sieve(limit):
    """Return the list of primes below ``limit`` (simple Eratosthenes)."""
    flags = bytearray(b"\x01") * limit
    flags[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if flags[i]:
            step = i
            start = i * i
            flags[start:limit:step] = b"\x00" * ((limit - 1 - start) // step + 1)
    return [i for i in range(limit) if flags[i]]


SMALL_PRIMES = sieve(1000)
SMALL_SET = frozenset(SMALL_PRIMES)

PRIMORIAL = 1
for _p in SMALL_PRIMES:
    PRIMORIAL *= _p


def is_prime(n):
    """Deterministic primality test for n < 2**64."""
    if n < 1000:
        return n in SMALL_SET
    if n % 2 == 0:
        return False
    # Write n - 1 = d * 2**s with d odd.
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    if n < 3215031751:
        bases = (2, 3, 5, 7)
    elif n < 341550071728321:
        bases = (2, 3, 5, 7, 11, 13, 17)
    else:
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    for a in bases:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard_brent(n):
    """Return a non-trivial factor of composite n (Brent's rho)."""
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    y = (n * 2654435761) % n
    c = 1 + ((n >> 16) % 1000)
    # A batch of 64 keeps the overshoot replay cheap while still
    # amortising the gcd cost over many rho steps.
    batch = 64
    while True:
        g = 1
        r = 1
        q = 1
        x = y
        ys = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                take = batch if batch < r - k else r - k
                for _ in range(take):
                    y = (y * y + c) % n
                    q = (q * abs(x - y)) % n
                g = gcd(q, n)
                k += batch
            r <<= 1
        if g == n:
            # The batch overshot: replay it one step at a time.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
            if g == n:
                # Unlucky parameters; retry with fresh ones.  This
                # also keeps tiny inputs from looping forever.
                c += 1
                y = (y + 1) % n
                if y < 2:
                    y += 2
                continue
        return g


def split(n, out):
    """Append the prime factors of n (with multiplicity) to out."""
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    root = isqrt(n)
    if root * root == n:
        split(root, out)
        split(root, out)
        return
    d = pollard_brent(n)
    split(d, out)
    split(n // d, out)


def factor(n):
    """Return the sorted list of prime factors of n, with multiplicity."""
    factors = []
    rest = n
    shared = gcd(rest, PRIMORIAL)
    if shared > 1:
        for p in SMALL_PRIMES:
            if shared % p == 0:
                while rest % p == 0:
                    factors.append(p)
                    rest //= p
                if rest == 1:
                    break
    if rest > 1:
        split(rest, factors)
    factors.sort()
    return factors


def solve_text(text):
    numbers = text.split()
    if not numbers:
        return ""
    count = int(numbers[0])
    values = [int(tok) for tok in numbers[1:1 + count]]
    cache = {}
    lines = []
    for value in values:
        line = cache.get(value)
        if line is None:
            line = " ".join(str(p) for p in factor(value))
            cache[value] = line
        lines.append(line)
    return "\n".join(lines) + ("\n" if lines else "")


def main():
    if os.path.isdir("/input"):
        names = [name for name in os.listdir("/input")
                 if name.endswith(".in")]
        if names:
            name = sorted(names)[0]
            with open(os.path.join("/input", name), "r") as handle:
                text = handle.read()
            os.makedirs("/output", exist_ok=True)
            out_name = name[:-3] + ".out"
            with open(os.path.join("/output", out_name), "w") as handle:
                handle.write(solve_text(text))
            return
    sys.stdout.write(solve_text(sys.stdin.read()))


if __name__ == "__main__":
    main()
