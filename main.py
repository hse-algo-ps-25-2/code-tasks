from heap import ErrorMessages, Heap

__all__ = ["ErrorMessages", "heap_sort"]


def heap_sort(items: list) -> list:
    """Возвращает новый список, упорядоченный по неубыванию.

    Сортировка выполняется классом `Heap`. Исходный список не изменяется.
    Элементы должны быть попарно сравнимы операцией `<`.

    :param items: список сравнимых элементов
    :raises TypeError: `items` не список либо элементы несравнимы
    :return: новый отсортированный список
    """
    heap = Heap()
    heap.heapify(items)
    return [heap.pop() for _ in range(len(heap))]


def main():
    heap = Heap()
    for value in (3, 1, 2):
        heap.push(value)
    print("Минимум:", heap.top())
    print("Извлечено:", heap.pop())
    items = [5, 8, 1, 4, -7, 6, 12, 19, -6]
    built = Heap()
    built.heapify(items)
    print("Корень после построения:", built.top())
    print("Исходный список:", items)
    print("Отсортированный список:", heap_sort(items))


if __name__ == "__main__":
    main()
