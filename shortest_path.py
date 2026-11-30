from queue import Queue

from graph_validation import ErrorMessages, validate_graph, validate_vertex
from unreachable_vertex_error import UnreachableVertexError
from vertex_state import VertexState


def _validate_graph(graph: list[list[int]], start: int, goal: int):
    validate_graph(graph)
    if len(graph) == 0:
        raise TypeError(ErrorMessages.GRAPH_EMPTY_ERROR)

    vertex_count = len(graph)

    validate_vertex(start, vertex_count)
    validate_vertex(goal, vertex_count)


def shortest_path(graph: list[list[int]], start: int, goal: int) -> list[int]:
    """Возвращает кратчайший по числу рёбер путь из start в goal.

    graph — список списков. Вершины — индексы 0, 1, ..., n - 1.
    graph[i] — концы дуг, выходящих из i. Путь содержит start и goal.
    При start == goal путь состоит из одной вершины. Списки смежности
    при этом всё равно проверяются.

    :param graph: списки смежности орграфа
    :param start: номер начальной вершины
    :param goal: номер конечной вершины
    :raises TypeError: Граф задают списком списков целых номеров вершин
    :raises TypeError: Номер вершины должен быть целым числом
    :raises ValueError: Номер вершины вне диапазона
    :raises UnreachableVertexError: Вершина недостижима
    :return: вершины кратчайшего пути
    """
    _validate_graph(graph, start, goal)
    vertex_count = len(graph)

    queue = Queue()
    queue.enqueue(start)

    parent: list[int | None] = [None] * vertex_count
    vertex_states = [VertexState.UNOPENED] * vertex_count
    vertex_states[start] = VertexState.OPEN

    while not queue.is_empty():
        vertex = queue.dequeue()

        if vertex == goal:
            break

        for sibling_vertex in graph[vertex]:
            if vertex_states[sibling_vertex] == VertexState.UNOPENED:
                vertex_states[sibling_vertex] = VertexState.OPEN
                parent[sibling_vertex] = vertex
                queue.enqueue(sibling_vertex)

        vertex_states[vertex] = VertexState.PROCESSED

    if vertex_states[goal] == VertexState.UNOPENED:
        raise UnreachableVertexError()

    result = []
    node = goal

    while node is not None:
        result.append(node)
        node = parent[node]

    result.reverse()

    return result
