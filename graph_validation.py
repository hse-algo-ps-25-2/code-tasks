from enum import StrEnum


class ErrorMessages(StrEnum):
    """Перечисление сообщений об ошибках"""

    GRAPH_TYPE_ERROR = "Граф задают списком списков целых номеров вершин"
    GRAPH_EMPTY_ERROR = "Граф не должен быть пустым"
    VERTEX_VALUE_ERROR = "Номер вершины вне диапазона"
    VERTEX_TYPE_ERROR = "Номер вершины должен быть целым числом"


def validate_graph(graph: list[list[int]]) -> None:
    """Проверяет, что граф — список списков целых номеров вершин,
    а номера вершин лежат в диапазоне от 0 до n-1.

    :param graph: проверяемый объект
    :raises TypeError: аргумент не является списком списков целых номеров
    :raises ValueError: номер вершины вне диапазона от 0 до n-1
    :return: ничего не возвращает
    """
    type_error = TypeError("Граф задают списком списков целых номеров вершин")

    if not isinstance(graph, list):
        raise type_error

    n = len(graph)

    for row in graph:
        if not isinstance(row, list):
            raise type_error
        for vertex in row:
            if isinstance(vertex, bool) or not isinstance(vertex, int):
                raise type_error
            if vertex < 0 or vertex >= n:
                raise ValueError("Номер вершины вне диапазона")


def validate_vertex(vertex: int, vertex_count: int):
    """Проверяет, что номер вершины — целое число от 0 до vertex_count - 1.

    :param vertex: проверяемый номер вершины
    :param vertex_count: количество вершин в графе
    :raises TypeError: номер вершины не является целым числом или имеет тип bool
    :raises ValueError: номер вершины вне допустимого диапазона
    :return: ничего не возвращает
    """
    if not isinstance(vertex, int) or isinstance(vertex, bool):
        raise TypeError(ErrorMessages.VERTEX_TYPE_ERROR)
    if not (vertex >= 0 and vertex < vertex_count):
        raise ValueError(ErrorMessages.VERTEX_VALUE_ERROR)
