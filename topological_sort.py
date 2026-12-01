from directed_cycle_error import DirectedCycleError
from graph_traversal import traverse_graph
from graph_validation import validate_graph
from stack import Stack
from vertex_state import VertexState


def check_for_cycle(
    source_vertex: int, target_vertex: int, target_state: VertexState
) -> None:
    """Проверяет на наличие цикла в графе.

    :param source_vertex: начало дуги
    :param target_vertex: конец дуги
    :param target_state: состояние конца дуги
    :raises DirectedCycleError: дуга ведёт к открытой вершине
    """
    if target_state == VertexState.OPEN:
        raise DirectedCycleError()


def topological_sort(graph: list[list[int]]) -> list[int]:
    """Возвращает вершины орграфа в топологическом порядке.

    graph — список списков. Вершины — индексы 0, 1, ..., n - 1.
    graph[i] — концы дуг, выходящих из i. Результат содержит каждую вершину
    один раз, и начало каждой дуги стоит в нём раньше конца.

    :param graph: списки смежности орграфа
    :raises TypeError: Граф задают списком списков целых номеров вершин
    :raises ValueError: Номер вершины вне диапазона
    :return: номера вершин в топологическом порядке
    """
    validate_graph(graph)
    reversed_order: list[int] = []
    traverse_graph(
        graph,
        start_vertices=range(len(graph)),
        open_vertex_container=Stack(),
        on_vertex_opening=check_for_cycle,
        on_vertex_processed=reversed_order.append,
    )

    return reversed_order[::-1]
