from collections.abc import Callable, Iterable

from container import Container
from vertex_state import VertexState


def traverse_graph(
    graph: list[list[int]],
    start_vertices: Iterable[int],
    open_vertex_container: Container,
    on_vertex_opening: Callable[[int, int, VertexState], None],
    on_vertex_processed: Callable[[int], None] | None = None,
) -> list[VertexState]:
    """Обходит орграф в порядке, заданном контейнером открытых вершин.

    :param graph: список списков. Вершины — индексы 0, 1, ..., n - 1.
    :param start_vertices: вершины, с которых начинается обход
    :param open_vertex_container: контейнер для открытых вершин
    :param on_vertex_opening: процедура, которая вызывается перед возможным открытием
      вершины, и получает начало и конец дуги, а также состояние вершины конца
    :param on_vertex_processed: процедура, которая вызывается после обработки вершины
    :return: состояния вершин после обхода
    """
    vertex_count = len(graph)
    vertex_states = [VertexState.UNOPENED] * vertex_count
    child_numbers = [0] * vertex_count

    for start_vertex in start_vertices:
        if vertex_states[start_vertex] != VertexState.UNOPENED:
            continue

        vertex_states[start_vertex] = VertexState.OPEN
        open_vertex_container.push(start_vertex)

        while not open_vertex_container.is_empty():
            vertex = open_vertex_container.peek()
            child_num = child_numbers[vertex]

            if child_num == len(graph[vertex]):
                open_vertex_container.pop()
                vertex_states[vertex] = VertexState.PROCESSED
                if on_vertex_processed is not None:
                    on_vertex_processed(vertex)
                continue

            child_numbers[vertex] += 1
            child_vertex = graph[vertex][child_num]
            child_vertex_state = vertex_states[child_vertex]
            on_vertex_opening(vertex, child_vertex, child_vertex_state)

            if child_vertex_state == VertexState.UNOPENED:
                vertex_states[child_vertex] = VertexState.OPEN
                open_vertex_container.push(child_vertex)

    return vertex_states
