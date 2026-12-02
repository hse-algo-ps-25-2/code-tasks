from random import Random

from staged_task import StagedTask


def generate_johnson_task(
    tasks_quantity, lower_bound, upper_bound, downtimes_quantity, seed=None
):
    """
    Генератор задач для решения с помощью алгоритма Джонсона.


    :param tasks_quantity: Количество задач.
    :param lower_bound: Нижняя граница длительности задач.
    :param upper_bound: Верхняя граница длительности задач.
    :param downtimes_quantity: Количество задач с простоем.
    :param seed: Сид для генерации случайных чисел.
    :return: Список сгенерированных задач.
    :raise ValueError: Если переданные значения некорректны.
    """
    if tasks_quantity < 1:
        raise ValueError("Количество задач не может быть меньше 1")
    if downtimes_quantity < 1:
        raise ValueError("Количество задач с простоем не может быть меньше 1")
    if downtimes_quantity >= tasks_quantity:
        raise ValueError(
            "Количество задач с простоем не может быть больше" \
            "или равно общему числу задач"
        )
    if lower_bound < 1:
        raise ValueError("Нижняя граница длительности задач не может быть меньше 1")
    if upper_bound <= lower_bound:
        raise ValueError(
            "Верхняя граница длительности задач не может быть меньше" \
            "или равна нижней границе"
        )

    rnd = Random(seed)
    max_duration_value = rnd.randint(lower_bound, upper_bound - 1)
    tasks_without_downtime_quantity = tasks_quantity - downtimes_quantity

    prefilled_group_stage_one_durations = []
    for _ in range(tasks_without_downtime_quantity):
        first_stage = rnd.randint(lower_bound, max_duration_value)
        prefilled_group_stage_one_durations.append(first_stage)

    prefilled_group_stage_one_durations.sort()
    prefilled_group_stage_two_durations = prefilled_group_stage_one_durations[1:] + [
        max_duration_value
    ]

    tasks_required_downtime = [False] * tasks_without_downtime_quantity + [
        True
    ] * downtimes_quantity
    rnd.shuffle(tasks_required_downtime)

    tasks = []
    prefilled_tasks_index = 0

    for index, has_downtime in enumerate(tasks_required_downtime):
        if has_downtime:
            first_stage = rnd.randint(max_duration_value + 1, upper_bound)
            second_stage = rnd.randint(lower_bound, max_duration_value)
        else:
            first_stage = prefilled_group_stage_one_durations[prefilled_tasks_index]
            second_stage = prefilled_group_stage_two_durations[prefilled_tasks_index]
            prefilled_tasks_index += 1

        task = StagedTask(str(index), [first_stage, second_stage])
        tasks.append(task)

    return tasks
