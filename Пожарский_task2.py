import random
import string

N = 31              # число ячеек (простое, из диапазона 10..100)
M = 8               # длина случайной строки
ALPHABET = string.ascii_lowercase + string.digits


# 1. Хеш-функция FNV-1a (без встроенной hash())
def my_hash(key: str, size: int) -> int:
    h = 2166136261                          # начальное значение FNV
    for ch in key:
        h ^= ord(ch)                        # подмешиваем символ
        h = (h * 16777619) & 0xFFFFFFFF     # умножаем, оставляем 32 бита
    return h % size                         # индекс 0..size-1


# 2. Хеш-таблица с разрешением коллизий методом цепочек
class HashTable:
    def __init__(self, size: int):
        if not 10 <= size <= 100:
            raise ValueError("N должно быть от 10 до 100")
        self.size = size
        self.buckets = [[] for _ in range(size)]
        self._idx = 0

    def insert(self, key: str) -> None:
        chain = self.buckets[my_hash(key, self.size)]
        if key not in chain:                # дубликаты не добавляем
            chain.append(key)

    def __contains__(self, key: str) -> bool:
        return key in self.buckets[my_hash(key, self.size)]

    def __iter__(self):
        self._idx = 0                       # каждый обход начинаем сначала
        return self

    def __next__(self) -> int:
        if self._idx >= self.size:
            raise StopIteration
        length = len(self.buckets[self._idx])
        self._idx += 1
        return length


# 3. Генератор случайной строки длины m
def random_string(m: int) -> str:
    return "".join(random.choice(ALPHABET) for _ in range(m))


# 4. Эксперимент на N^2 различных строках
def main():
    random.seed(42)                         # чтобы отчёт воспроизводился

    keys = set()                            # set гарантирует уникальность
    while len(keys) < N * N:
        keys.add(random_string(M))

    table = HashTable(N)
    for key in sorted(keys):                # порядок не зависит от запуска
        table.insert(key)

    lengths = list(table)                   # длины цепочек через итератор

    print(f"N = {N}, строк = {N * N}, длина строки = {M}\n")
    print("Ячейка  Длина  Гистограмма")
    for i, length in enumerate(lengths):
        print(f"{i:>6}  {length:>5}  {'#' * length}")

    mean = sum(lengths) / N
    chi2 = sum((x - mean) ** 2 / mean for x in lengths)

    print(f"\nВсего элементов: {sum(lengths)}")
    print(f"Среднее: {mean:.1f}")
    print(f"Минимум: {min(lengths)}")
    print(f"Максимум: {max(lengths)}")
    print(f"Пустых ячеек: {lengths.count(0)}")
    print(f"Коллизий (вставок в занятую ячейку): "
          f"{sum(x - 1 for x in lengths if x > 0)}")
    print(f"Хи-квадрат: {chi2:.1f} (для равномерного хеша около {N - 1})")

    # Проверки
    assert all(key in table for key in keys)
    assert "нет_такой_строки" not in table
    assert list(table) == lengths           # повторный обход работает



if __name__ == "__main__":
    main()
