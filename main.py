import os
import sys
from math import gcd, isqrt, prod


def _primes_upto(limit):
    sieve = bytearray(b"\x01") * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, isqrt(limit) + 1):
        if sieve[i]:
            sieve[i * i:limit + 1:i] = b"\x00" * ((limit - i * i) // i + 1)
    return [i for i in range(limit + 1) if sieve[i]]


_SMALL_PRIMES = _primes_upto(10000)
# One gcd against this primorial reveals every prime factor <= 10000
# of a number at once, in C, instead of 1229 Python trial divisions.
_PRIMORIAL = prod(_SMALL_PRIMES)

# Deterministic Miller-Rabin bases: the seven magic bases cover every
# integer below 2**64, and smaller inputs need only the first few
# prime bases (thresholds are the standard deterministic ones).
_MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
_MR_SMALL = (
    (2047, (2,)),
    (1373653, (2, 3)),
    (9080191, (31, 73)),
    (25326001, (2, 3, 5)),
    (3215031751, (2, 3, 5, 7)),
    (4759123141, (2, 7, 61)),
    (1152302898747, (2, 3, 5, 7, 11)),
    (341550071728321, (2, 3, 5, 7, 11, 13, 17)),
)


def _is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    bases = _MR_BASES
    for limit, small_bases in _MR_SMALL:
        if n < limit:
            bases = small_bases
            break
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


def _strip_small(n, out):
    """Remove prime factors <= 10000 from n, appending them to out."""
    g = gcd(n, _PRIMORIAL)
    if g == 1:
        return n
    # g is the square-free product of the small primes dividing n.
    for p in _SMALL_PRIMES:
        if g == 1 or p * p > g:
            break
        if g % p == 0:
            while n % p == 0:
                n //= p
                out.append(p)
            g //= p
    if g > 1:
        # No factor <= sqrt(g) remains, so g itself is prime.
        while n % g == 0:
            n //= g
            out.append(g)
    return n


def _pollard_rho(n):
    """Return a proper factor of the composite n (Brent's variant).

    Differences from the anchor are multiplied together and only one
    gcd is taken per batch of 64 steps, which keeps the Python-level
    loop down to two modular multiplications per step.
    """
    if n % 2 == 0:
        return 2
    c = 1
    y = 2
    r = 1
    batch = 64
    while True:
        x = y
        for _ in range(r):
            y = (y * y + c) % n
        k = 0
        restart = False
        while k < r:
            ys = y
            q = 1
            steps = batch if batch < r - k else r - k
            for _ in range(steps):
                y = (y * y + c) % n
                q = (q * (x - y)) % n
            g = gcd(q, n)
            if g != 1:
                if g == n:
                    # Several factors collided in one batch (or the
                    # walk cycled); replay it step by step.
                    y = ys
                    g = 1
                    for _ in range(steps):
                        y = (y * y + c) % n
                        g = gcd(x - y, n)
                        if g != 1:
                            break
                if 1 < g < n:
                    return g
                # Unusable polynomial; try the next one.
                c += 1
                y = 2 + c
                r = 1
                restart = True
                break
            k += steps
        if not restart:
            r <<= 1


def _push_piece(owner, piece, chunks, results):
    if piece == 1:
        return
    # Every piece descends from a number whose prime factors up to
    # 10000 were stripped, so a piece up to 10000**2 cannot be
    # composite: it would need a factor at most its square root.
    if piece <= 100000000 or _is_prime(piece):
        results[owner].append(piece)
        return
    root = isqrt(piece)
    if root * root == piece and _is_prime(root):
        results[owner].append(root)
        results[owner].append(root)
        return
    chunks.append((owner, piece))


def _factor_chunks(chunks, results):
    # Batch gcd pass: if numbers in the batch share a prime factor
    # (a common way such batches are generated), one product and one
    # gcd per number split them all without any Pollard walk.  For a
    # chunk v in the product P, gcd(v, (P mod v*v) // v) is exactly
    # the part of v shared with the other chunks.
    for _ in range(3):
        if len(chunks) < 4:
            break
        modulus = prod(value for _, value in chunks)
        remaining = []
        progressed = False
        for owner, value in chunks:
            g = gcd(value, (modulus % (value * value)) // value)
            if 1 < g < value:
                progressed = True
                _push_piece(owner, g, remaining, results)
                _push_piece(owner, value // g, remaining, results)
            else:
                remaining.append((owner, value))
        chunks = remaining
        if not progressed:
            break
    while chunks:
        owner, value = chunks.pop()
        divisor = _pollard_rho(value)
        _push_piece(owner, divisor, chunks, results)
        _push_piece(owner, value // divisor, chunks, results)


def factor_batch(numbers):
    results = [[] for _ in numbers]
    chunks = []
    first_seen = {}
    duplicates = []
    for owner, n in enumerate(numbers):
        if n in first_seen:
            duplicates.append((owner, n))
            continue
        first_seen[n] = owner
        if n < 2:
            continue
        rest = _strip_small(n, results[owner])
        if rest > 1:
            _push_piece(owner, rest, chunks, results)
    if chunks:
        _factor_chunks(chunks, results)
    for owner, n in duplicates:
        results[owner] = list(results[first_seen[n]])
    for factors in results:
        factors.sort()
    return results


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    count = nums[0]
    numbers = nums[1:1 + count]
    if len(numbers) < count:
        numbers = nums[1:]
    lines = [" ".join(map(str, factors)) for factors in factor_batch(numbers)]
    return ("\n".join(lines) + "\n").encode()


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        names = [name for name in os.listdir(in_dir) if name.endswith(".in")]
    except OSError:
        names = []
    if names:
        for name in sorted(names):
            with open(os.path.join(in_dir, name), "rb") as fh:
                result = solve(fh.read())
            with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as fh:
                fh.write(result)
    else:
        sys.stdout.buffer.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
