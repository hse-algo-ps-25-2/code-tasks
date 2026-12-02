import unittest
from queue import Queue

from graph_traversal import traverse_graph
from stack import Stack
from vertex_state import VertexState


def _ignore_edge(source, target, state):
    pass


class TestGraphTraversal(unittest.TestCase):
    """Тесты универсального обхода графа"""

    def test_empty_graph(self):
        """Обход пустого графа"""
        for container in (Stack, Queue):
            with self.subTest(container=container.__name__):
                edges = []
                processed_vertices = []

                def record_edge(source, target, state):
                    edges.append((source, target, state))

                states = traverse_graph(
                    [], [], container(), record_edge, processed_vertices.append
                )

                self.assertEqual(states, [])
                self.assertEqual(edges, [])
                self.assertEqual(processed_vertices, [])

    def test_single_vertex(self):
        """Обход графа, содержащего единственную вершину"""
        for container in (Stack, Queue):
            with self.subTest(container=container.__name__):
                edges = []
                processed_vertices = []

                def record_edge(source, target, state):
                    edges.append((source, target, state))

                states = traverse_graph(
                    [[]], [0], container(), record_edge, processed_vertices.append
                )

                self.assertEqual(states, [VertexState.PROCESSED])
                self.assertEqual(edges, [])
                self.assertEqual(processed_vertices, [0])

    def test_no_start_vertices(self):
        """Если начальные вершины не переданы, все вершины графа остаются неоткрытыми"""
        for container in (Stack, Queue):
            with self.subTest(container=container.__name__):
                edges = []
                processed_vertices = []

                def record_edge(source, target, state):
                    edges.append((source, target, state))

                states = traverse_graph(
                    [[1], []], [], container(), record_edge, processed_vertices.append
                )

                self.assertEqual(states, [VertexState.UNOPENED] * 2)
                self.assertEqual(edges, [])
                self.assertEqual(processed_vertices, [])

    def test_isolated_vertices_start_order(self):
        """Несколько изолированных вершин обрабатываются в порядке,
        определенном очередностью начальных вершин
        """
        for container in (Stack, Queue):
            with self.subTest(container=container.__name__):
                processed_vertices = []

                traverse_graph(
                    [[], [], []],
                    [2, 0, 1],
                    container(),
                    _ignore_edge,
                    processed_vertices.append,
                )

                self.assertEqual(processed_vertices, [2, 0, 1])

    def test_diamond(self):
        """Общий сток в ромбовидном графе обрабатывается ровно один раз"""
        for container in (Stack, Queue):
            with self.subTest(container=container.__name__):
                processed_vertices = []

                traverse_graph(
                    [[1, 2], [3], [3], []],
                    [0],
                    container(),
                    _ignore_edge,
                    processed_vertices.append,
                )

                self.assertCountEqual(processed_vertices, [0, 1, 2, 3])

    def test_directed_cycle(self):
        """Обход ориентированного цикла завершается без повторной обработки вершин"""
        for container in (Stack, Queue):
            with self.subTest(container=container.__name__):
                edges = []
                processed_vertices = []

                def record_edge(source, target, state):
                    edges.append((source, target))

                states = traverse_graph(
                    [[1], [2], [0]],
                    [0],
                    container(),
                    record_edge,
                    processed_vertices.append,
                )

                self.assertEqual(states, [VertexState.PROCESSED] * 3)
                self.assertCountEqual(processed_vertices, [0, 1, 2])
                self.assertCountEqual(edges, [(0, 1), (1, 2), (2, 0)])

    def test_loop(self):
        """Петля просматривается только один раз"""
        for container in (Stack, Queue):
            with self.subTest(container=container.__name__):
                edges = []
                processed_vertices = []

                def record_edge(source, target, state):
                    edges.append((source, target))

                states = traverse_graph(
                    [[0]], [0], container(), record_edge, processed_vertices.append
                )

                self.assertEqual(states, [VertexState.PROCESSED])
                self.assertEqual(edges, [(0, 0)])
                self.assertEqual(processed_vertices, [0])

    def test_duplicate_edges(self):
        """Каждая кратная дуга просматривается, но ее конечная вершина
        обрабатывается только один раз
        """
        for container in (Stack, Queue):
            with self.subTest(container=container.__name__):
                edges = []
                processed_vertices = []

                def record_edge(source, target, state):
                    edges.append((source, target))

                traverse_graph(
                    [[1, 1], [2, 2], []],
                    [0],
                    container(),
                    record_edge,
                    processed_vertices.append,
                )

                self.assertCountEqual(edges, [(0, 1), (0, 1), (1, 2), (1, 2)])
                self.assertCountEqual(processed_vertices, [0, 1, 2])

    def test_processing_follows_outgoing_edges(self):
        """Когда вершина обработана, просмотрены все исходящие из нее дуги"""
        processed_edges_and_vertices = []

        def record_edge(source, target, state):
            processed_edges_and_vertices.append((source, target))

        def record_processed_vertex(vertex):
            processed_edges_and_vertices.append(vertex)

        traverse_graph(
            [[1, 2], [], []],
            [0],
            Queue(),
            record_edge,
            record_processed_vertex,
        )

        self.assertEqual(processed_edges_and_vertices, [(0, 1), (0, 2), 0, 1, 2])

    def test_graph_unchanged(self):
        """Обход не изменяет переданный граф"""
        for container in (Stack, Queue):
            with self.subTest(container=container.__name__):
                graph = [[1, 2], [2], []]

                traverse_graph(graph, [0], container(), _ignore_edge)

                self.assertEqual(graph, [[1, 2], [2], []])

    def test_container_empty_after_traversal(self):
        """После успешного обхода контейнер открытых вершин пуст"""
        for container in (Stack, Queue):
            with self.subTest(container=container.__name__):
                open_vertex_container = container()

                traverse_graph(
                    [[1, 2], [2], []], [0], open_vertex_container, _ignore_edge
                )

                self.assertTrue(open_vertex_container.is_empty())


if __name__ == "__main__":
    unittest.main()
