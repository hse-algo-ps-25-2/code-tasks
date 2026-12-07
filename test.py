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

    def test_heapify_not_list(self):
        """Для построения нужен список"""
        with self.assertRaises(TypeError) as error:
            Heap().heapify(1)
        self.assertEqual(str(error.exception), ErrorMessages.NOT_LIST)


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


if __name__ == "__main__":
    unittest.main()
