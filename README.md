# crack-128-factorer-fast

[![make.fun bounty](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/zhangzy3g-code/crack-128-factorer-fast/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/zhangzy3g-code/crack-128-factorer-fast/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Fast prime factorization of up to 128 integers (each between 2 and
2^62 - 1) in pure Python, written for make.fun's "Crack 128 Big
Numbers" bounty. For every input number it prints its prime factors
in ascending order, with multiplicity, space-separated on one line.

## How it works

The solver combines three classic ingredients, each chosen to keep
the expensive work proportional to the hard part of the input:

1. **Primorial-gcd trial division.** The primes below 1000 are
   sieved once and multiplied into a primorial. A single
   `gcd(n, primorial)` reveals exactly which small primes divide
   `n`, so only those are divided out (with full multiplicity)
   instead of trial-dividing by all 168 small primes.
2. **Deterministic Miller-Rabin.** Primality uses the smallest base
   set that is provably exact for the size of `n`: bases
   (2, 3, 5, 7) below 3,215,031,751, bases (2, 3, 5, 7, 11, 13, 17)
   below 341,550,071,728,321, and the seven-base set
   (2, 325, 9375, 28178, 450775, 9780504, 1795265022) that is exact
   for all `n < 2^64`. There is no probabilistic error.
3. **Pollard-Brent rho.** Composite remainders are split with
   Brent's variant of Pollard's rho, batching 64 steps per gcd to
   amortise the gcd cost. If a batch overshoots and yields `n`
   itself, the batch is replayed step by step; if that still gives
   `n`, the polynomial parameters are perturbed and it retries.
   Perfect squares are split directly via `isqrt` before rho runs.

Repeated input values are cached, so duplicates cost nothing.

## Usage

In the bounty sandbox the program reads the single `<id>.in` file
in `/input` (first line `N`, then `N` integers) and writes
`/output/<id>.out`. For local use, without `/input`, it reads the
same format from stdin and writes to stdout:

```sh
printf '3\n360\n999999937\n1000000016000000063\n' | python3 main.py
# 2 2 2 3 3 5
# 999999937
# 1000000007 1000000009
```

No dependencies beyond the Python 3 standard library.

## License

MIT, see [LICENSE](LICENSE).
