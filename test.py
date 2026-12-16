import unittest

from abstract_schedule import AbstractSchedule
from constants import (
    SCHEDULE_ITEM_DOWNTIME_STR_TEMPL,
    SCHEDULE_ITEM_STR_TEMPL,
    SCHEDULE_STR_TEMPL,
    STAGED_TASK_STR_TEMPL,
    TASK_STR_TEMPL,
)
from conveyor_schedule import ConveyorSchedule
from errors import (
    ErrorMessages,
    ErrorTemplates,
    ScheduleArgumentError,
    ScheduleItemError,
    TaskArgumentError,
)
from schedule_item import ScheduleItem
from staged_task import StagedTask
from task import Task


class TestConveyorSchedule(unittest.TestCase):
    """Примеры конвейерного расписания"""

    def test_class_inheritance(self):
        """Проверяет наследование от класса AbstractSchedule"""
        schedule = ConveyorSchedule([StagedTask("a", [1, 1])])
        self.assertIsInstance(schedule, AbstractSchedule)

    def test_none_tasks(self):
        """Проверяет выброс исключения при передаче некорректного параметра
        списка задач."""
        with self.assertRaises(ScheduleArgumentError) as error:
            ConveyorSchedule(None)
        self.assertEqual(ErrorMessages.TASKS_NOT_LIST, str(error.exception))

    def test_empty_tasks(self):
        """Проверяет выброс исключения при передаче пустого списка задач."""
        with self.assertRaises(ScheduleArgumentError) as error:
            ConveyorSchedule([])
        self.assertEqual(ErrorMessages.TASKS_EMPTY_LIST, str(error.exception))

    def test_tasks_contains_non_task(self):
        """Проверяет выброс исключения при передаче в списке задачи в
        некорректном формате."""
        tasks = [StagedTask("a", [1, 1]), StagedTask("b", [1, 1]), "non task object"]
        with self.assertRaises(ScheduleArgumentError) as error:
            ConveyorSchedule(tasks)
        self.assertEqual(ErrorTemplates.INVALID_TASK.format(2), str(error.exception))

    def test_not_int_executor_idx(self):
        """Проверяет выброс исключения при передаче не корректного индекса
        исполнителя."""
        tasks = [StagedTask("a", [1, 1]), StagedTask("b", [1, 1])]
        schedule = ConveyorSchedule(tasks)
        incorrect_idx = [-1, 1.1, None, "str", []]
        for idx in incorrect_idx:
            with self.subTest(idx=idx):
                with self.assertRaises(ScheduleArgumentError) as error:
                    schedule.get_schedule_for_executor(idx)
                self.assertEqual(ErrorMessages.EXECUTOR_NOT_INT, str(error.exception))

    def test_out_of_range_executor_idx(self):
        """Проверяет выброс исключения при передаче не корректного индекса
        исполнителя."""
        tasks = [StagedTask("a", [1, 1]), StagedTask("b", [1, 1])]
        schedule = ConveyorSchedule(tasks)
        incorrect_idx = [len(tasks), len(tasks) + 1]
        for idx in incorrect_idx:
            with self.subTest(idx=idx):
                with self.assertRaises(ScheduleArgumentError) as error:
                    schedule.get_schedule_for_executor(idx)
                self.assertEqual(
                    ErrorMessages.EXECUTOR_OUT_OF_RANGE, str(error.exception)
                )

    def test_str(self):
        """Проверяет корректность приведения расписания к строковому типу."""
        tasks = [StagedTask("a", [1, 1]), StagedTask("b", [1, 1])]
        schedule = ConveyorSchedule(tasks)
        str_schedule = SCHEDULE_STR_TEMPL.format(3, 2, 2)
        self.assertEqual(str_schedule, str(schedule))

    def test_single_task(self):
        """Проверяет корректность составления расписания для одной задачи."""
        task_a = StagedTask("a", [1, 2])
        schedule = ConveyorSchedule([task_a])
        stage1_schedule = (
            ScheduleItem(task_a, 0, 1),
            ScheduleItem(None, 1, 2),
        )
        stage2_schedule = (
            ScheduleItem(None, 0, 1),
            ScheduleItem(task_a, 1, 2),
        )
        self.assertEqual(tuple([task_a]), schedule.tasks)
        self.assertEqual(1, schedule.task_count)
        self.assertEqual(3, schedule.duration)
        self.assertEqual(stage1_schedule, schedule.get_schedule_for_executor(0))
        self.assertEqual(stage2_schedule, schedule.get_schedule_for_executor(1))

    def test_double_task(self):
        """Проверяет корректность составления расписания для двух задач."""
        task_a = StagedTask("a", [2, 1])
        task_b = StagedTask("b", [1, 2])
        schedule = ConveyorSchedule([task_a, task_b])
        stage1_schedule = (
            ScheduleItem(task_b, 0, 1),
            ScheduleItem(task_a, 1, 2),
            ScheduleItem(None, 3, 1),
        )
        stage2_schedule = (
            ScheduleItem(None, 0, 1),
            ScheduleItem(task_b, 1, 2),
            ScheduleItem(task_a, 3, 1),
        )
        self.assertEqual(tuple([task_a, task_b]), schedule.tasks)
        self.assertEqual(2, schedule.task_count)
        self.assertEqual(4, schedule.duration)
        self.assertEqual(stage1_schedule, schedule.get_schedule_for_executor(0))
        self.assertEqual(stage2_schedule, schedule.get_schedule_for_executor(1))

    def test_equal_stages(self):
        """Проверяет расписание, в котором этапы одной задачи равны"""
        task_a = StagedTask("a", [2, 2])
        task_b = StagedTask("b", [3, 1])
        schedule = ConveyorSchedule([task_a, task_b])
        stage1_schedule = (
            ScheduleItem(task_a, 0, 2),
            ScheduleItem(task_b, 2, 3),
            ScheduleItem(None, 5, 1),
        )
        stage2_schedule = (
            ScheduleItem(None, 0, 2),
            ScheduleItem(task_a, 2, 2),
            ScheduleItem(None, 4, 1),
            ScheduleItem(task_b, 5, 1),
        )
        self.assertEqual(tuple([task_a, task_b]), schedule.tasks)
        self.assertEqual(2, schedule.task_count)
        self.assertEqual(6, schedule.duration)
        self.assertEqual(stage1_schedule, schedule.get_schedule_for_executor(0))
        self.assertEqual(stage2_schedule, schedule.get_schedule_for_executor(1))

    def test_johnson_task_order(self):
        """Проверяет порядок Джонсона для обеих групп и задач с равными этапами."""
        cases = [
            ("early", {"a": [4, 5], "b": [1, 9], "c": [3, 7]}, ["b", "c", "a"]),
            ("late", {"a": [8, 2], "b": [7, 4], "c": [6, 3]}, ["b", "c", "a"]),
            (
                "mixed",
                {"a": [7, 2], "b": [3, 6], "c": [8, 4], "d": [1, 5]},
                ["d", "b", "c", "a"],
            ),
            (
                "equal_stages",
                {"a": [3, 3], "b": [5, 4], "c": [1, 6]},
                ["c", "a", "b"],
            ),
        ]
        for name, durations, expected_order in cases:
            with self.subTest(case=name):
                tasks = [
                    StagedTask(task_name, stages)
                    for task_name, stages in durations.items()
                ]
                original_tasks = tuple(tasks)
                schedule = ConveyorSchedule(tasks)

                for executor_idx in range(2):
                    with self.subTest(executor_idx=executor_idx):
                        actual_order = [
                            item.task_name
                            for item in schedule.get_schedule_for_executor(executor_idx)
                            if not item.is_downtime
                        ]
                        self.assertEqual(expected_order, actual_order)
                self.assertEqual(original_tasks, tuple(tasks))
                self.assertEqual(original_tasks, schedule.tasks)

    def test_no_intermediate_downtime(self):
        """Проверяет непрерывную работу второго исполнителя после начала работ."""
        task_a = StagedTask("a", [1, 5])
        task_b = StagedTask("b", [2, 4])
        task_c = StagedTask("c", [3, 2])
        schedule = ConveyorSchedule([task_c, task_a, task_b])
        stage1_schedule = (
            ScheduleItem(task_a, 0, 1),
            ScheduleItem(task_b, 1, 2),
            ScheduleItem(task_c, 3, 3),
            ScheduleItem(None, 6, 6),
        )
        stage2_schedule = (
            ScheduleItem(None, 0, 1),
            ScheduleItem(task_a, 1, 5),
            ScheduleItem(task_b, 6, 4),
            ScheduleItem(task_c, 10, 2),
        )
        self.assertEqual(stage1_schedule, schedule.get_schedule_for_executor(0))
        self.assertEqual(stage2_schedule, schedule.get_schedule_for_executor(1))
        self.assertEqual(12, schedule.duration)

    def test_multiple_intermediate_downtimes(self):
        """Проверяет несколько простоев при ожидании завершения первого этапа."""
        task_a = StagedTask("a", [2, 3])
        task_b = StagedTask("b", [7, 2])
        task_c = StagedTask("c", [9, 1])
        schedule = ConveyorSchedule([task_c, task_b, task_a])
        stage1_schedule = (
            ScheduleItem(task_a, 0, 2),
            ScheduleItem(task_b, 2, 7),
            ScheduleItem(task_c, 9, 9),
            ScheduleItem(None, 18, 1),
        )
        stage2_schedule = (
            ScheduleItem(None, 0, 2),
            ScheduleItem(task_a, 2, 3),
            ScheduleItem(None, 5, 4),
            ScheduleItem(task_b, 9, 2),
            ScheduleItem(None, 11, 7),
            ScheduleItem(task_c, 18, 1),
        )
        self.assertEqual(stage1_schedule, schedule.get_schedule_for_executor(0))
        self.assertEqual(stage2_schedule, schedule.get_schedule_for_executor(1))
        self.assertEqual(19, schedule.duration)

    def test_no_downtime_when_stages_meet(self):
        """Проверяет отсутствие простоя при совпадении границ соседних этапов."""
        task_a = StagedTask("a", [2, 3])
        task_b = StagedTask("b", [3, 1])
        task_c = StagedTask("c", [1, 2])
        schedule = ConveyorSchedule([task_b, task_a, task_c])
        stage2_schedule = (
            ScheduleItem(None, 0, 1),
            ScheduleItem(task_c, 1, 2),
            ScheduleItem(task_a, 3, 3),
            ScheduleItem(task_b, 6, 1),
        )
        self.assertEqual(stage2_schedule, schedule.get_schedule_for_executor(1))
        self.assertEqual(7, schedule.duration)

    def test_schedule_duration(self):
        """Проверяет общую длительность с учётом всех простоев исполнителей."""
        cases = [
            ("single_early", {"a": [2, 7]}, 9),
            ("single_late", {"a": [7, 2]}, 9),
            ("equal_stages", {"a": [2, 2], "b": [2, 2], "c": [2, 2]}, 8),
            ("slow_first", {"a": [2, 3], "b": [7, 2], "c": [9, 1]}, 19),
            ("slow_second", {"a": [1, 5], "b": [2, 4], "c": [3, 2]}, 12),
            ("mixed", {"a": [7, 2], "b": [3, 6], "c": [8, 4], "d": [1, 5]}, 21),
        ]
        for name, durations, expected_duration in cases:
            with self.subTest(case=name):
                tasks = [
                    StagedTask(task_name, stages)
                    for task_name, stages in durations.items()
                ]
                schedule = ConveyorSchedule(tasks)
                self.assertEqual(expected_duration, schedule.duration)

                for executor_idx in range(2):
                    with self.subTest(executor_idx=executor_idx):
                        row = schedule.get_schedule_for_executor(executor_idx)
                        self.assertEqual(0, row[0].start)
                        self.assertEqual(expected_duration, row[-1].end)
                        for previous, current in zip(row, row[1:]):
                            self.assertEqual(previous.end, current.start)

    def test_fractional_stage_durations(self):
        """Проверяет интервалы и простои для дробных длительностей этапов."""
        task_a = StagedTask("a", [0.1, 0.2])
        task_b = StagedTask("b", [0.4, 0.1])
        schedule = ConveyorSchedule([task_b, task_a])
        expected_rows = (
            (
                ScheduleItem(task_a, 0, 0.1),
                ScheduleItem(task_b, 0.1, 0.4),
                ScheduleItem(None, 0.5, 0.1),
            ),
            (
                ScheduleItem(None, 0, 0.1),
                ScheduleItem(task_a, 0.1, 0.2),
                ScheduleItem(None, 0.3, 0.2),
                ScheduleItem(task_b, 0.5, 0.1),
            ),
        )
        for executor_idx, expected_row in enumerate(expected_rows):
            with self.subTest(executor_idx=executor_idx):
                actual_row = schedule.get_schedule_for_executor(executor_idx)
                self.assertEqual(len(expected_row), len(actual_row))
                for expected, actual in zip(expected_row, actual_row):
                    self.assertEqual(expected.task_name, actual.task_name)
                    self.assertEqual(expected.is_downtime, actual.is_downtime)
                    self.assertAlmostEqual(expected.start, actual.start)
                    self.assertAlmostEqual(expected.duration, actual.duration)
                    self.assertAlmostEqual(expected.end, actual.end)
                self.assertAlmostEqual(0.6, actual_row[-1].end)
        self.assertAlmostEqual(0.6, schedule.duration)


class TestTask(unittest.TestCase):
    name = "a"
    duration = 1
    task = Task(name, duration)

    def test_init_incorrect_name(self):
        """Проверяет выброс исключения при некорректном названии задачи"""
        incorrect_name_values = [None, 1, 1.1, True, []]
        for value in incorrect_name_values:
            with self.assertRaises(TaskArgumentError) as error:
                Task(value, self.duration)
            self.assertEqual(ErrorMessages.NOT_STR_NAME, str(error.exception))

    def test_init_empty_name(self):
        """Проверяет выброс исключения если название задачи является пустой
        строкой"""
        with self.assertRaises(TaskArgumentError) as error:
            Task("", self.duration)
        self.assertEqual(ErrorMessages.EMPTY_NAME, str(error.exception))

    def test_init_incorrect_duration(self):
        """Проверяет выброс исключения при некорректной продолжительности
        задачи"""
        incorrect_duration_values = [None, "1", []]
        for value in incorrect_duration_values:
            with self.assertRaises(TaskArgumentError) as error:
                Task(self.name, value)
            self.assertEqual(ErrorMessages.NOT_NUMBER_DUR, str(error.exception))

    def test_init_non_positive_duration(self):
        """Проверяет выброс исключения если продолжительность задачи меньше или
        равна нулю"""
        incorrect_name_values = [0, -1, -0.1]
        for value in incorrect_name_values:
            with self.assertRaises(TaskArgumentError) as error:
                Task(self.name, value)
            self.assertEqual(ErrorMessages.NEG_NUMBER_DUR, str(error.exception))

    def test_str(self):
        """Проверка приведения задачи к строковому типу"""
        self.assertEqual(
            TASK_STR_TEMPL.format(self.name, self.duration), str(self.task)
        )

    def test_name_property(self):
        """Проверка свойства name"""
        self.assertEqual(self.task.name, self.name)

    def test_duration_property(self):
        """Проверка свойства duration"""
        self.assertEqual(self.task.duration, self.duration)

    def test_eq(self):
        """Проверка операции эквивалентности заданий"""
        task1 = Task("a", 1)
        task2 = Task("a", 1)
        self.assertTrue(task1 == task2)
        self.assertTrue(hash(task1) == hash(task2))

    def test_not_eq(self):
        """Проверка операции неэквивалентности заданий"""
        task1 = Task("a", 1)
        task2 = Task("a", 1.1)
        self.assertTrue(task1 != task2)
        self.assertTrue(hash(task1) != hash(task2))


class TestStagedTask(unittest.TestCase):
    name = "a"
    stage_0_duration = 1
    stage_1_duration = 2
    stage_2_duration = 3
    stage_durations = [stage_0_duration, stage_1_duration, stage_2_duration]
    task = StagedTask(name, stage_durations)

    def test_class_inheritance(self):
        """Проверяет наследование от класса Task"""
        self.assertIsInstance(self.task, Task)

    def test_init_incorrect_name(self):
        """Проверяет выброс исключения при некорректном названии задачи"""
        incorrect_name_values = [None, 1, 1.1, True, []]
        for value in incorrect_name_values:
            with (
                self.subTest(name=value),
                self.assertRaises(TaskArgumentError) as error,
            ):
                StagedTask(value, self.stage_durations)
            self.assertEqual(ErrorMessages.NOT_STR_NAME, str(error.exception))

    def test_init_empty_name(self):
        """Проверяет выброс исключения если название задачи является пустой
        строкой"""
        with self.assertRaises(TaskArgumentError) as error:
            StagedTask("", self.stage_durations)
        self.assertEqual(ErrorMessages.EMPTY_NAME, str(error.exception))

    def test_init_not_list_duration(self):
        """Проверяет выброс исключения при некорректном типе данных списка
        этапов задачи"""
        incorrect_durations_values = [None, "1", {}]
        for value in incorrect_durations_values:
            with (
                self.subTest(name=value),
                self.assertRaises(TaskArgumentError) as error,
            ):
                StagedTask(self.name, value)
            self.assertEqual(ErrorMessages.NOT_LIST_DUR, str(error.exception))

    def test_init_empty_list_duration(self):
        """Проверяет выброс исключения при передаче пустого списка этапов
        задачи"""
        with self.assertRaises(TaskArgumentError) as error:
            StagedTask(self.name, [])
        self.assertEqual(ErrorMessages.EMPTY_LIST_DUR, str(error.exception))

    def test_init_incorrect_duration(self):
        """Проверяет выброс исключения при некорректной продолжительности
        этапа задачи"""
        incorrect_duration_values = [None, "1", []]
        for value in incorrect_duration_values:
            with (
                self.subTest(name=value),
                self.assertRaises(TaskArgumentError) as error,
            ):
                stage_durations = [self.stage_0_duration, value]
                StagedTask(self.name, stage_durations)
            self.assertEqual(
                ErrorTemplates.NOT_NUMBER_DUR.format(1), str(error.exception)
            )

    def test_init_non_positive_duration(self):
        """Проверяет выброс исключения если продолжительность этапа задачи
        меньше или равна нулю"""
        incorrect_duration_values = [0, -1, -0.1]
        for value in incorrect_duration_values:
            with (
                self.subTest(name=value),
                self.assertRaises(TaskArgumentError) as error,
            ):
                stage_durations = [self.stage_0_duration, value]
                StagedTask(self.name, stage_durations)
            self.assertEqual(
                ErrorTemplates.NEG_NUMBER_DUR.format(1), str(error.exception)
            )

    def test_str(self):
        """Проверка приведения задачи к строковому типу"""
        task_str = STAGED_TASK_STR_TEMPL.format(
            self.name, sum(self.stage_durations), len(self.stage_durations)
        )
        self.assertEqual(task_str, str(self.task))

    def test_name_property(self):
        """Проверка свойства name"""
        self.assertEqual(self.task.name, self.name)

    def test_duration_property(self):
        """Проверка свойства duration"""
        self.assertEqual(self.task.duration, sum(self.stage_durations))

    def test_stage_count_property(self):
        """Проверка свойства stage_count"""
        self.assertEqual(self.task.stage_count, len(self.stage_durations))

    def test_stage_durations_property(self):
        """Проверка свойства stage_count"""
        self.assertEqual(self.task.stage_durations, tuple(self.stage_durations))

    def test_stage_duration(self):
        """Проверка метода получения длительности этапа"""
        self.assertEqual(self.task.stage_duration(1), self.stage_1_duration)

    def test_stage_duration_not_int_idx(self):
        """Проверка выброса исключения при нечисловом индексе этапа"""
        incorrect_idx_values = [None, "1", -1, 1.1, {}]
        for value in incorrect_idx_values:
            with (
                self.subTest(value=value),
                self.assertRaises(TaskArgumentError) as error,
            ):
                self.task.stage_duration(value)
            self.assertEqual(ErrorMessages.STAGE_NOT_INT, str(error.exception))

    def test_stage_duration_incorrect_idx(self):
        """Проверка выброса исключения при некорректном индексе этапа"""
        with self.assertRaises(TaskArgumentError) as error:
            self.task.stage_duration(len(self.stage_durations) + 1)
        self.assertEqual(ErrorMessages.STAGE_OUT_OF_RANGE, str(error.exception))

    def test_eq(self):
        """Проверка операции эквивалентности заданий"""
        task1 = StagedTask("a", [1, 1, 1])
        task2 = StagedTask("a", [1, 1, 1])
        self.assertTrue(task1 == task2)
        self.assertTrue(hash(task1) == hash(task2))

    def test_not_eq(self):
        """Проверка операции неэквивалентности заданий"""
        task1 = StagedTask("a", [1.1, 1, 1])
        task2 = StagedTask("a", [1, 1, 1])
        self.assertTrue(task1 != task2)
        self.assertTrue(hash(task1) != hash(task2))


class TestScheduleItem(unittest.TestCase):

    def test_init_not_number_start(self):
        """Проверяет выброс исключения при некорректном указании времени
        начала выполнения задачи - передано не число"""
        incorrect_values = [None, "str", []]
        for value in incorrect_values:
            with self.assertRaises(ScheduleItemError) as error:
                ScheduleItem(None, value, 1)
            self.assertEqual(ErrorMessages.START_NOT_NUMBER, str(error.exception))

    def test_init_negative_start(self):
        """Проверяет выброс исключения при указании времени
        начала выполнения задачи меньше нуля"""
        with self.assertRaises(ScheduleItemError) as error:
            ScheduleItem(None, -1, 1)
        self.assertEqual(ErrorMessages.START_NEG_NUMBER, str(error.exception))

    def test_init_not_number_duration(self):
        """Проверяет выброс исключения при некорректном указании
        продолжительности выполнения задачи - передано не число"""
        incorrect_values = [None, "str", []]
        for value in incorrect_values:
            with self.assertRaises(ScheduleItemError) as error:
                ScheduleItem(None, 1, value)
            self.assertEqual(ErrorMessages.DUR_NOT_NUMBER, str(error.exception))

    def test_init_not_pos_duration(self):
        """Проверяет выброс исключения при указании продолжительности
        выполнения задачи меньше или равной нулю"""
        incorrect_values = [0, -1, -0.1]
        for value in incorrect_values:
            with self.assertRaises(ScheduleItemError) as error:
                ScheduleItem(None, 1, value)
            self.assertEqual(ErrorMessages.DUR_NOT_POS_NUMBER, str(error.exception))

    def test_init_integers(self):
        """Проверяет инициализацию объекта класса с целочисленными значениями"""
        task_name = "task"
        start = 0
        duration = 1
        row = ScheduleItem(Task(task_name, 1), start, duration)
        self.assertEqual(task_name, row.task_name)
        self.assertEqual(start, row.start)
        self.assertEqual(duration, row.duration)
        self.assertEqual(start + duration, row.end)
        self.assertFalse(row.is_downtime)

    def test_init_floats_downtime(self):
        """Проверяет инициализацию объекта класса с вещественными значениями
        и признаком простоя"""
        start = 1.1
        duration = 0.25
        item = ScheduleItem(None, start, duration)
        self.assertEqual("downtime", item.task_name)
        self.assertEqual(start, item.start)
        self.assertEqual(duration, item.duration)
        self.assertEqual(start + duration, item.end)
        self.assertTrue(item.is_downtime)
        err = SCHEDULE_ITEM_DOWNTIME_STR_TEMPL.format(start, start + duration)
        self.assertEqual(err, str(item))

    def test_str(self):
        """Проверка приведения объекта класса без простоя к строковому типу"""
        task_name = "task"
        start = 0
        duration = 1
        item = ScheduleItem(Task(task_name, duration), start, duration)
        str_item = SCHEDULE_ITEM_STR_TEMPL.format(task_name, start, start + duration)
        self.assertEqual(str_item, str(item))

    def test_str_downtime(self):
        """Проверка приведения объекта класса с простоем к строковому типу"""
        start = 1.1
        duration = 10
        item = ScheduleItem(None, start, duration)
        str_item = SCHEDULE_ITEM_DOWNTIME_STR_TEMPL.format(start, start + duration)
        self.assertEqual(str_item, str(item))

        def test_invalid_stage_count(self):
        """Проверяет выброс исключения, если у задачи не два этапа."""
        cases = [
            ([StagedTask("a", [1])], 0),
            ([StagedTask("a", [1, 2]), StagedTask("b", [1, 2, 3])], 1),
        ]
        for tasks, invalid_idx in cases:
            with self.subTest(invalid_idx=invalid_idx):
                with self.assertRaises(ScheduleArgumentError) as error:
                    ConveyorSchedule(tasks)
                self.assertEqual(
                    ErrorTemplates.INVALID_STAGE_CNT.format(invalid_idx),
                    str(error.exception),
                )

    def test_johnson_order_with_ties(self):
        """Проверяет порядок работ при совпадении длительностей этапов в группах Джонсона."""
        tasks = [
            StagedTask("a", [5, 2]),
            StagedTask("b", [2, 6]),
            StagedTask("c", [4, 2]),
            StagedTask("d", [2, 4]),
            StagedTask("e", [3, 3]),
            StagedTask("f", [3, 5]),
        ]
        schedule = ConveyorSchedule(tasks)
        expected_order = ["b", "d", "e", "f", "a", "c"]
        for executor_idx in range(schedule.executor_count):
            with self.subTest(executor_idx=executor_idx):
                actual_order = [
                    item.task_name
                    for item in schedule.get_schedule_for_executor(executor_idx)
                    if not item.is_downtime
                ]
                self.assertEqual(expected_order, actual_order)

    def test_downtime_totals_and_boundaries(self):
        """Проверяет суммарные простои исполнителей, начальный и конечный простои."""
        tasks = [
            StagedTask("a", [6, 2]),
            StagedTask("b", [2, 5]),
            StagedTask("c", [4, 1]),
            StagedTask("d", [3, 4]),
        ]
        schedule = ConveyorSchedule(tasks)
        first_row = schedule.get_schedule_for_executor(0)
        second_row = schedule.get_schedule_for_executor(1)

        self.assertTrue(first_row[-1].is_downtime)
        self.assertEqual(1, first_row[-1].duration)
        self.assertTrue(second_row[0].is_downtime)
        self.assertEqual(2, second_row[0].duration)

        for executor_idx in range(schedule.executor_count):
            with self.subTest(executor_idx=executor_idx):
                row = schedule.get_schedule_for_executor(executor_idx)
                work_time = sum(item.duration for item in row if not item.is_downtime)
                downtime = sum(item.duration for item in row if item.is_downtime)
                stage_sum = sum(task.stage_duration(executor_idx) for task in tasks)
                self.assertEqual(stage_sum, work_time)
                self.assertEqual(schedule.duration - stage_sum, downtime)

    def test_duration_invariant_to_input_order(self):
        """Проверяет независимость общей длительности от исходного порядка задач."""
        base_tasks = [
            StagedTask("a", [7, 2]),
            StagedTask("b", [3, 6]),
            StagedTask("c", [8, 4]),
            StagedTask("d", [1, 5]),
            StagedTask("e", [4, 9]),
        ]
        permutations = [
            base_tasks,
            list(reversed(base_tasks)),
            [base_tasks[2], base_tasks[0], base_tasks[4], base_tasks[1], base_tasks[3]],
            [base_tasks[3], base_tasks[4], base_tasks[1], base_tasks[2], base_tasks[0]],
        ]
        expected_duration = ConveyorSchedule(base_tasks).duration
        self.assertEqual(25, expected_duration)
        for idx, perm in enumerate(permutations):
            with self.subTest(permutation=idx):
                schedule = ConveyorSchedule(perm)
                self.assertEqual(2, schedule.executor_count)
                self.assertEqual(expected_duration, schedule.duration)


if __name__ == "__main__":
    unittest.main()
