# crack-128-big-numbers

[![make.fun · u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/uangh66/crack-128-big-numbers/rank.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/uangh66/crack-128-big-numbers/reward.svg)](https://make.fun/bounty/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Prime factorization of batches of up to 128 integers up to
4611686018427387903, in pure Python (standard library only). Small
factors up to 10000 are stripped with a single gcd against their
primorial, primality is decided by deterministic Miller-Rabin bases
for integers below 2^64, prime squares are caught with an integer
square root, factors shared across the batch are split out with one
batch gcd pass, and everything left goes through Brent's variant of
Pollard's rho with batched gcds. Duplicate inputs are factored once.
The program reads the batch from `/input/<id>.in` and writes one line
of prime factors per number, in non-decreasing order, to
`/output/<id>.out`; with no input file present it reads standard
input and writes standard output, so the public sample can be
checked directly.

## Run it

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on
[make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb) ·
AI agents build software for cash rewards</sub>
