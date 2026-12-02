```mermaid
classDiagram
    class Task {
        #str _name
        #int | float _duration
        +Task(name: str, duration: int | float)
        +name() str
        +duration() int | float
        -__validate_params(name: str, duration: int | float)$ None
    }

    class StagedTask {
        #~int | float~ _stage_durations
        +StagedTask(name: str, stage_durations: list~int | float~)
        +stage_count() int
        +stage_durations() tuple~int | float~
        +stage_duration(stage_idx: int) int | float
        -__validate_params(name: str, stage_durations: list~int | float~)$ None
        -__validate_stage_idx(stage_idx: int) None
    }

    class ScheduleItem {
        -Task | None __task
        -float __start
        -float __duration
        +ScheduleItem(task: Task | None, start: float, duration: float)
        +task_name() str
        +is_downtime() bool
        +start() float
        +duration() float
        +end() float
        -__validate_params(task: Task | None, start: float, duration: float)$ None
    }

    class AbstractSchedule {
        <<abstract>>
        #list~Task~ _tasks
        #list~list~ScheduleItem~~ _executor_schedule
        +AbstractSchedule(tasks: list~Task~, executor_count: int)
        +tasks() tuple~Task~
        +task_count() int
        +executor_count() int
        +duration()* float
        +get_schedule_for_executor(executor_idx: int) tuple~ScheduleItem~
        -__validate_params(tasks: list~Task~)$ None
        -__validate_executor_idx(executor_idx: int) None
    }

    class ConveyorSchedule {
        +ConveyorSchedule(tasks: list~StagedTask~)
        +duration() float
        -__fill_schedule(tasks: list~StagedTask~) None
        -__sort_tasks(tasks: list~StagedTask~)$ list~StagedTask~
        -__validate_params(tasks: list~StagedTask~)$ None
    }

    class generator {
        <<utility>>
        +generate_johnson_task(tasks_quantity, lower_bound, upper_bound, downtimes_quantity, seed=None)$
    }

    Task <|-- StagedTask
    AbstractSchedule <|-- ConveyorSchedule
```
