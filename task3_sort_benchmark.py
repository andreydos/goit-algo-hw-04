#!/usr/bin/env python3
"""
Порівняння сортування злиттям, вставками та Timsort (CPython: sorted / list.sort)
за часом виконання (timeit) на різних наборах даних.
"""

from __future__ import annotations

import random
import timeit
from typing import Callable, List, Sequence, Tuple

# cpython використовує timsort в list.sort і sorted
def timsort(arr: List[int]) -> List[int]:
    return sorted(arr)


def insertion_sort(arr: List[int]) -> List[int]:
    """квадрат O(n2) в середньому/гіршому випадку, якщо вже sorted то близько O(n)"""
    a = arr[:]
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key
    return a


def _merge(left: List[int], right: List[int]) -> List[int]:
    out: List[int] = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            out.append(left[i])
            i += 1
        else:
            out.append(right[j])
            j += 1
    out.extend(left[i:])
    out.extend(right[j:])
    return out


def merge_sort(arr: List[int]) -> List[int]:
    """merge sort, по ідеї O(n*log n)"""
    if len(arr) <= 1:
        return arr[:]
    mid = len(arr) // 2
    return _merge(merge_sort(arr[:mid]), merge_sort(arr[mid:]))


def dataset_random(n: int, seed: int = 42) -> List[int]:
    rng = random.Random(seed)
    return [rng.randint(-1_000_000, 1_000_000) for _ in range(n)]


def dataset_sorted(n: int) -> List[int]:
    return list(range(n))


def dataset_reversed_sorted(n: int) -> List[int]:
    return list(range(n - 1, -1, -1))


def dataset_nearly_sorted(n: int, seed: int = 7, swaps: int | None = None) -> List[int]:
    """Майже відсортований масив: кілька випадкових обмінів."""
    a = list(range(n))
    rng = random.Random(seed)
    k = swaps if swaps is not None else max(1, n // 100)
    for _ in range(k):
        i, j = rng.randrange(n), rng.randrange(n)
        a[i], a[j] = a[j], a[i]
    return a


Algorithm = Tuple[str, Callable[[List[int]], List[int]]]

ALGORITHMS: List[Algorithm] = [
    ("insertion_sort", insertion_sort),
    ("merge_sort", merge_sort),
    ("Timsort (sorted)", timsort),
]


def bench_seconds(func: Callable[[List[int]], List[int]], data: List[int], repeat: int = 7) -> float:
    """Мінімальний час одного повного сортування (секунди), той самий data для всіх."""
    timer = timeit.Timer(lambda: func(data))
    return min(timer.repeat(repeat=repeat, number=1))


def run_suite(title: str, sizes: Sequence[int], factory: Callable[[int], List[int]]) -> None:
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")
    for n in sizes:
        data = factory(n)
        expected = sorted(data)
        print(f"\n--- n = {n} ---")
        for name, func in ALGORITHMS:
            got = func(data)
            assert got == expected, f"{name}: невірний результат при n={n}"
            t = bench_seconds(func, data)
            print(f"  {name:22s}  {t:.6f} s")


def print_conclusions() -> None:
    print(
        """

Висновки (на основі емпіричних замірів і відомої теорії)
----------------------------------------------------------------

1. Сортування вставками на випадкових і несприятливих масивах має порядок O(n2);
   на великих n воно суттєво повільніше за алгоритми з O(n*log n).

2. Сортування злиттям тримається біля O(n*log n) і майже не залежить від того,
   чи масив спочатку впорядкований (немає лінійного найкращого випадку як у вставок на sorted даних).

3. Timsort у вимірах відповідає виклику sorted(): у CPython це той самий алгоритм.
   На великих випадкових масивах порядок O(n*log n), плюс швидка реалізація на C.

4. Для вже відсортованого масиву вставки дають близько O(n), злиття залишається O(n*log n)
   (видно в таблиці «Вже відсортовані»). Timsort на C часто швидший за вставки в чистому Python.

5. У робочих проєктах раціональніше використовувати sorted() і .sort(): це Timsort у CPython,
   менше ризику помилок у власній реалізації і краща продуктивність на великих даних.
"""
    )


def main() -> None:
    random.seed(42)
    print(
        "Порівняння: insertion_sort, merge_sort, Timsort (вбудований sorted у CPython).\n"
        "Час: мінімум з кількох прогонів timeit на одному й тому ж масиві (секунди)."
    )

    # велике n щоб було видно n2 vs n*log n на рандомі
    run_suite(
        "Випадкові дані (оцінка середнього випадку; зростання n)",
        (500, 2_000, 5_000, 10_000),
        dataset_random,
    )
    run_suite(
        "Вже відсортовані дані (найкращий випадок для вставок; адаптивність Timsort)",
        (2_000, 10_000, 30_000),
        dataset_sorted,
    )
    run_suite(
        "Зворотний порядок (близько до найгіршого для вставок)",
        (500, 2_000, 4_000),
        dataset_reversed_sorted,
    )
    run_suite(
        "Майже відсортовані дані (невеликі порушення порядку)",
        (2_000, 10_000),
        dataset_nearly_sorted,
    )

    print_conclusions()


if __name__ == "__main__":
    main()
