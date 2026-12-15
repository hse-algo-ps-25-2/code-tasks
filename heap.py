from enum import Enum, StrEnum


class ErrorMessages(StrEnum):
    """Перечисление сообщений об ошибках"""

    INCORRECT_HEAP_TYPE = "Тип кучи не является экземпляром класса HeapType"
    EMPTY_POP = "Попытка удалить элемент из пустой кучи"
    EMPTY_TOP = "Куча пуста"
    NOT_LIST = "Набор не является списком"
    INCOMPARABLE_ITEM = "Элемент несравним с элементами кучи"
    INCOMPARABLE_ITEMS = "Элементы набора несравнимы"


class HeapType(Enum):
    """Тип двоичной кучи"""

    MIN = "min"
    MAX = "max"


class Heap:
    """Двоичная куча.

    В мин-куче ключ каждого родителя не больше ключей его детей.
    В макс-куче ключ каждого родителя не меньше ключей его детей.
    `pop` и `top` возвращают ключ корня.
    """

    def __init__(self, heap_type: HeapType = HeapType.MIN):
        """Создаёт пустую кучу.

        :param heap_type: `HeapType.MIN` или `HeapType.MAX`; по умолчанию мин-куча
        :raises TypeError: `heap_type` не является `HeapType`
        """
        if not isinstance(heap_type, HeapType):
            raise TypeError(ErrorMessages.INCORRECT_HEAP_TYPE)
        self._heap_type = heap_type
        self._items = []

    def _parent(self, item_index: int) -> int:
        """Возвращает индекс родителя элемента.

        :param item_index: индекс элемента
        """
        return (item_index - 1) // 2

    def _left_child(self, item_index: int) -> int:
        """Возвращает индекс левого потомка элемента.

        :param item_index: индекс элемента
        """
        return 2 * item_index + 1

    def _right_child(self, item_index: int) -> int:
        """Возвращает индекс правого потомка элемента.

        :param item_index: индекс элемента
        """
        return 2 * item_index + 2

    def _swap(self, first_index: int, second_index: int) -> None:
        """Меняет местами элементы по указанным индексам.

        :param first_index: индекс первого элемента
        :param second_index: индекс второго элемента
        """
        self._items[first_index], self._items[second_index] = (
            self._items[second_index],
            self._items[first_index],
        )

    def _has_higher_priority(self, first_item, second_item) -> bool:
        """Выполняет сравнение элементов с учетом типа кучи.

        :param first_item: первый элемент
        :param second_item: второй элемент
        """
        if self._heap_type is HeapType.MIN:
            return first_item < second_item
        return second_item < first_item

    def _validate_item_comparable(self, item) -> None:
        """Проверяет сравнимость элемента с элементами кучи.

        :param item: элемент для проверки
        :raises TypeError: элемент несравним с элементами кучи
        """
        if not self._items:
            return
        try:
            item < self._items[0]
        except TypeError as error:
            raise TypeError(ErrorMessages.INCOMPARABLE_ITEM) from error

    def _validate_items(self, items: list) -> None:
        """Проверяет, что набор элементов задан списком сравнимых элементов.

        :param items: набор элементов для проверки
        :raises TypeError: набор не является списком или элементы несравнимы
        """
        if not isinstance(items, list):
            raise TypeError(ErrorMessages.NOT_LIST)

        try:
            if items:
                for item in items[1:]:
                    self._has_higher_priority(item, items[0])
        except TypeError as error:
            raise TypeError(ErrorMessages.INCOMPARABLE_ITEMS) from error

    def _sift_up(self, item_index: int) -> None:
        """Выполняет просеивание вверх.

        :param item_index: индекс элемента для просеивания
        """
        while item_index > 0:
            parent_index = self._parent(item_index)
            if not self._has_higher_priority(
                self._items[item_index], self._items[parent_index]
            ):
                break
            self._swap(item_index, parent_index)
            item_index = parent_index

    def _sift_down(self, item_index: int) -> None:
        """Выполняет просеивание вниз.

        :param item_index: индекс элемента для просеивания
        """
        while True:
            highest_priority_index = item_index
            left_child_index = self._left_child(item_index)
            right_child_index = self._right_child(item_index)

            if left_child_index < len(self._items) and self._has_higher_priority(
                self._items[left_child_index],
                self._items[highest_priority_index],
            ):
                highest_priority_index = left_child_index

            if right_child_index < len(self._items) and self._has_higher_priority(
                self._items[right_child_index],
                self._items[highest_priority_index],
            ):
                highest_priority_index = right_child_index

            if highest_priority_index == item_index:
                break

            self._swap(item_index, highest_priority_index)
            item_index = highest_priority_index

    def push(self, item) -> None:
        """Добавляет элемент.

        :param item: элемент, сравнимый с остальными операцией `<`
        :raises TypeError: элемент несравним с элементами кучи
        """
        self._validate_item_comparable(item)
        self._items.append(item)
        self._sift_up(len(self._items) - 1)

    def pop(self):
        """Удаляет и возвращает минимальный или максимальный элемент.

        :raises IndexError: куча пуста
        :return: удалённый элемент
        """
        if not self._items:
            raise IndexError(ErrorMessages.EMPTY_POP)

        root_item = self._items[0]
        last_item = self._items.pop()
        if self._items:
            self._items[0] = last_item
            self._sift_down(0)
        return root_item

    def top(self):
        """Возвращает минимальный или максимальный элемент, не удаляя его.

        :raises IndexError: куча пуста
        :return: элемент в корне
        """
        if not self._items:
            raise IndexError(ErrorMessages.EMPTY_TOP)
        return self._items[0]

    def heapify(self, items: list) -> None:
        """Заменяет содержимое кучи кучей из элементов списка.

        Исходный список не изменяется. Пустой список оставляет кучу пустой.
        Построение выполняется за линейное время.

        :param items: список элементов, попарно сравнимых операцией `<`
        :raises TypeError: `items` не список либо элементы несравнимы
        """
        self._validate_items(items)
        self._items = items.copy()
        for item_index in range(len(self._items) // 2 - 1, -1, -1):
            self._sift_down(item_index)

    def __len__(self) -> int:
        """Возвращает число элементов"""
        return len(self._items)
