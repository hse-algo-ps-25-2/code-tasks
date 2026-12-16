import unittest

from heap import ErrorMessages, Heap, HeapType
from main import heap_sort


class TestHeap(unittest.TestCase):
    """Набор тестов кучи"""

    def test_min_heap(self):
        """Мин-куча по умолчанию извлекает элементы по неубыванию"""
        heap = Heap()
        self.assertEqual(len(heap), 0)
        for value in (3, 1, 2):
            heap.push(value)
        self.assertEqual(len(heap), 3)
        self.assertEqual(heap.top(), 1)
        self.assertEqual(len(heap), 3)
        self.assertEqual([heap.pop() for _ in range(3)], [1, 2, 3])
        self.assertEqual(len(heap), 0)

    def test_empty_heap(self):
        """У пустой кучи нет корня"""
        heap = Heap()
        with self.assertRaises(IndexError) as error:
            heap.pop()
        self.assertEqual(str(error.exception), ErrorMessages.EMPTY_POP)
        with self.assertRaises(IndexError) as error:
            heap.top()
        self.assertEqual(str(error.exception), ErrorMessages.EMPTY_TOP)

    def test_max_heap(self):
        """Макс-куча извлекает больший элемент раньше"""
        heap = Heap(HeapType.MAX)
        heap.push(1)
        heap.push(3)
        self.assertEqual(heap.top(), 3)
        self.assertEqual(heap.pop(), 3)
        self.assertEqual(heap.pop(), 1)

    def test_heapify(self):
        """Построение мин-кучи из списка"""
        items = [3, 1, 2]
        heap = Heap()
        heap.heapify(items)
        self.assertEqual(items, [3, 1, 2])
        self.assertEqual(len(heap), 3)
        self.assertEqual(heap.top(), 1)
        self.assertEqual([heap.pop() for _ in range(3)], [1, 2, 3])

    def test_heapify_max(self):
        """Построение макс-кучи из списка"""
        items = [7, 1, 3, 9, 5]
        heap = Heap(HeapType.MAX)
        heap.heapify(items)

        self.assertEqual(items, [7, 1, 3, 9, 5])
        self.assertEqual(len(heap), 5)
        self.assertEqual(heap.top(), 9)
        self.assertEqual([heap.pop() for _ in range(5)], [9, 7, 5, 3, 1])

    def test_heapify_not_list(self):
        """Для построения нужен список"""
        with self.assertRaises(TypeError) as error:
            Heap().heapify(1)
        self.assertEqual(str(error.exception), ErrorMessages.NOT_LIST)

    def test_invalid_heap_type(self):
        """Тип кучи должен быть элементом HeapType"""
        for heap_type in ("min", "max", None, 123, "some string"):
            with self.subTest(heap_type=heap_type):
                with self.assertRaises(TypeError) as error:
                    Heap(heap_type)

                self.assertEqual(
                    str(error.exception), ErrorMessages.INCORRECT_HEAP_TYPE
                )

    def test_push_after_pop(self):
        """Вставка после извлечения сохраняет порядок кучи"""
        heaps = (
            (HeapType.MIN, [-2, 0, 3, 3, 5, 7]),
            (HeapType.MAX, [5, 3, 3, 0, -2, -4]),
        )

        for heap_type, expected_heap in heaps:
            with self.subTest(heap_type=heap_type):
                heap = Heap(heap_type)
                for value in (
                    -4,
                    -2,
                    0,
                    3,
                    3,
                    7,
                ):
                    heap.push(value)

                heap.pop()
                heap.push(5)

                actual_heap = [heap.pop() for _ in range(len(heap))]

                self.assertEqual(actual_heap, expected_heap)

    def test_push_incomparable_item(self):
        """Вставка несравнимого элемента вызывает TypeError и не изменяет кучу"""
        heap = Heap()
        heap.push(7)

        with self.assertRaises(TypeError) as error:
            heap.push("some string")

        self.assertEqual(str(error.exception), ErrorMessages.INCOMPARABLE_ITEM)
        self.assertEqual([heap.pop() for _ in range(len(heap))], [7])

    def test_heapify_invalid_input_preserves_heap(self):
        """Вызов heapify с аргументом некорректного типа вызывает TypeError
        и не меняет прежнюю кучу
        """
        for items in None, (1, 2), "some string":
            with self.subTest(items=items):
                heap = Heap()
                heap.push(7)

                with self.assertRaises(TypeError) as error:
                    heap.heapify(items)

                self.assertEqual(str(error.exception), ErrorMessages.NOT_LIST)
                self.assertEqual([heap.pop() for _ in range(len(heap))], [7])

    def test_heapify_incomparable_items_preserves_heap(self):
        """Построение кучи из несравнимых элементов вызывает TypeError
        и не меняет прежнюю кучу
        """
        heap = Heap()
        heap.push(7)

        with self.assertRaises(TypeError) as error:
            heap.heapify([3, 1, "some string"])

        self.assertEqual(str(error.exception), ErrorMessages.INCOMPARABLE_ITEMS)
        self.assertEqual([heap.pop() for _ in range(len(heap))], [7])

    def test_heapify_replaces_previous_heap(self):
        """Повторное построение кучи заменяет прежнюю кучу"""
        heap = Heap()
        heap.heapify(["c", "a", "b", "d"])
        heap.heapify([3, -2, 0])

        self.assertEqual([heap.pop() for _ in range(len(heap))], [-2, 0, 3])

    def test_heapify_from_empty_list_clears_heap(self):
        """Построение кучи из пустого списка очищает прежнюю кучу"""
        heap = Heap()
        heap.heapify([3, 1, 2])
        heap.heapify([])

        self.assertEqual(len(heap), 0)


class TestHeapSort(unittest.TestCase):
    """Набор тестов пирамидальной сортировки"""

    def test_empty(self):
        """Пустой список"""
        self.assertEqual(heap_sort([]), [])

    def test_two(self):
        """Два элемента"""
        items = [2, 1]
        self.assertEqual(heap_sort(items), [1, 2])
        self.assertEqual(items, [2, 1])

    def test_not_list(self):
        """Набор не список"""
        with self.assertRaises(TypeError) as error:
            heap_sort(1)
        self.assertEqual(str(error.exception), ErrorMessages.NOT_LIST)

    def test_other_invalid_input_types(self):
        """Сортировка должна принимать список"""
        for items in None, (1, 2), "abc":
            with self.subTest(items=items):
                with self.assertRaises(TypeError) as error:
                    heap_sort(items)

                self.assertEqual(str(error.exception), ErrorMessages.NOT_LIST)

    def test_reverse_sorted_input(self):
        """Убывающая последовательность сортируется по возрастанию"""
        self.assertEqual(heap_sort([4, 3, 2, 1]), [1, 2, 3, 4])

    def test_duplicates(self):
        """Сортировка сохраняет повторяющиеся значения"""
        self.assertEqual(heap_sort([5, -2, 0, 5, -2]), [-2, -2, 0, 5, 5])

    def test_int_and_float_numbers(self):
        """Сортировка списка с элементами типов int и float"""
        self.assertEqual(heap_sort([1.5, 0, -2.25, 1]), [-2.25, 0, 1, 1.5])

    def test_strings(self):
        """Строки сортируются в лексикографическом порядке"""
        self.assertEqual(
            heap_sort(["a", "c", "abc", "b"]),
            [
                "a",
                "abc",
                "b",
                "c",
            ],
        )

    def test_preserves_input(self):
        """Сортировка не меняет исходный список"""
        items = [3, 1, 2]
        heap_sort(items)

        self.assertEqual(items, [3, 1, 2])

    def test_sort_incomparable_items_preserves_input(self):
        """Ошибка сравнения не меняет исходный список"""
        items = [3, 1, "some string"]

        with self.assertRaises(TypeError):
            heap_sort(items)

        self.assertEqual(items, [3, 1, "some string"])


if __name__ == "__main__":
    unittest.main()
