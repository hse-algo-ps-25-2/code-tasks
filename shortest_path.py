from queue import Queue

from graph_traversal import traverse_graph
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
    parent: list[int | None] = [None] * vertex_count

    def record_parent(
        vertex: int, sibling_vertex: int, sibling_vertex_state: VertexState
    ) -> None:
        if sibling_vertex_state == VertexState.UNOPENED:
            parent[sibling_vertex] = vertex

    vertex_states = traverse_graph(
        graph,
        start_vertices=(start,),
        open_vertex_container=Queue(),
        on_vertex_opening=record_parent,
    )

    if vertex_states[goal] == VertexState.UNOPENED:
        raise UnreachableVertexError()

    result = []
    node = goal

    while node is not None:
        result.append(node)
        node = parent[node]

    result.reverse()

    return result
