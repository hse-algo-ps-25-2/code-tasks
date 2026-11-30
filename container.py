class Container:
    """Базовый класс контейнера для структур стека и очереди."""

    def is_empty(self) -> bool:
        """Проверяет, пуста ли коллекция."""
        raise NotImplementedError

    def push(self, value) -> None:
        """Добавляет элемент в коллекцию."""
        raise NotImplementedError

    def peek(self):
        """Возвращает следующий элемент без удаления."""
        raise NotImplementedError

    def pop(self):
        """Удаляет и возвращает следующий элемент."""
        raise NotImplementedError
