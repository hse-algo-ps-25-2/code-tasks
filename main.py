from shortest_path import shortest_path
from topological_sort import topological_sort


def main() -> None:
    graph = [[1, 2], [3], [4], [4], []]

    print("Топологический порядок", topological_sort(graph))
    print("Кратчайший путь из 0 в 4", shortest_path(graph, 0, 4))


if __name__ == "__main__":
    main()
