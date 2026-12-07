from enum import Enum, StrEnum


class ErrorMessages(StrEnum):
    """Перечисление сообщений об ошибках"""

    INCORRECT_HEAP_TYPE = "Тип кучи не является экземпляром класса HeapType"
    EMPTY_POP = "Попытка удалить элемент из пустой кучи"
    EMPTY_TOP = "Куча пуста"
    NOT_LIST = "Набор не является списком"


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
        pass

    def push(self, item) -> None:
        """Добавляет элемент.

        :param item: элемент, сравнимый с остальными операцией `<`
        :raises TypeError: элемент несравним с элементами кучи
        """
        pass

    def pop(self):
        """Удаляет и возвращает минимальный или максимальный элемент.

        :raises IndexError: куча пуста
        :return: удалённый элемент
        """
        pass

    def top(self):
        """Возвращает минимальный или максимальный элемент, не удаляя его.

        :raises IndexError: куча пуста
        :return: элемент в корне
        """
        pass

    def heapify(self, items: list) -> None:
        """Заменяет содержимое кучи кучей из элементов списка.

        Исходный список не изменяется. Пустой список оставляет кучу пустой.
        Построение выполняется за линейное время.

        :param items: список элементов, попарно сравнимых операцией `<`
        :raises TypeError: `items` не список либо элементы несравнимы
        """
        pass

    def __len__(self) -> int:
        """Возвращает число элементов"""
        pass
