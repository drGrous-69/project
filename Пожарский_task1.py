import random
from functools import reduce


def step(state):
    """Один шаг xorshift на 16 битах (сдвиги 7, 9, 8)."""
    state ^= (state << 7) & 0xFFFF
    state ^= state >> 9
    state ^= (state << 8) & 0xFFFF
    return state


def make_dice(seed):
    state = (seed & 0xFFFF) or 0xACE1   # 0 — тупик: из нуля получается только ноль

    def gen():
        nonlocal state
        state = step(state)
        while state > 65530:            # отбрасываем хвост, чтобы цифры были равновероятны
            state = step(state)
        return state % 10

    return gen


def evaluate(gen, n=10_000):
    """Функция высшего порядка: принимает любой кубик без аргументов."""
    def count(acc, digit):
        acc[digit] += 1
        return acc

    counts = reduce(count, map(lambda _: gen(), range(n)), [0] * 10)
    percents = list(map(lambda c: 100 * c / n, counts))
    squares = map(lambda c: (n / 10 - c) ** 2, counts)
    sko = (reduce(lambda a, b: a + b, squares) / 10) ** 0.5
    return percents, sko


def find_period(step_fn, s0):
    """Возвращает (длина предпериода, длина периода) по внутреннему состоянию."""
    seen = {}
    state, i = s0, 0
    while state not in seen:
        seen[state] = i
        state = step_fn(state)
        i += 1
    return seen[state], i - seen[state]


if __name__ == "__main__":
    SEED = 2026
    for n in (10_000, 100_000):
        random.seed(SEED)
        mine, mine_sko = evaluate(make_dice(SEED), n)
        std, std_sko = evaluate(lambda: random.randint(0, 9), n)

        print(f"\nN = {n}")
        print("цифра   мой, %   random, %")
        for d in range(10):
            print(f"{d:>5} {mine[d]:>8.2f} {std[d]:>10.2f}")
        print(f"СКО   {mine_sko:>8.2f} {std_sko:>10.2f}")

    print("\n(предпериод, период):", find_period(step, SEED))
