import os
from datetime import datetime, timedelta
from pathlib import Path

from app.calendar_syntax.day import HOUR_SPLIT, TASK_REGION, SPECIAL_CHARACTER
CALENDAR_LOCATION = "calendar_test"
TASKS_LOCATION = CALENDAR_LOCATION + "/tasks"
CWD = os.getcwd()


def get_hours():
    return [str(x) for x in range(24)]


class Task:
    def __init__(
        self,
        name: str,
        description: str,
        start_time: str,
        end_time: str,
        calendar_location: Path | None,
    ):
        self.name = name
        self.description = description
        self.start_time = start_time
        self.end_time = end_time

        self.location = self._save()
        self.calendar_location = calendar_location
        if calendar_location:
            self._save_in_calendar(calendar_location)

    def _save(self) -> Path:
        task_location = (
            Path(CWD) / TASKS_LOCATION / str(datetime.now().year) / self.name
        )
        task_location.parent.mkdir(parents=True, exist_ok=True)
        with task_location.open("w", encoding="utf-8"):
            task_location.write_text(self._create_task_text(with_desc=True))

        return task_location

    def _create_task_text(self, *, with_desc: bool = False):
        tt = TASK_REGION.replace(SPECIAL_CHARACTER, self.name)
        if with_desc:
            tt += f"Description: {self.description if self.description else ''}" + "\n"
        return tt

    def _save_in_calendar(self, location: Path):
        def add_task(hour: str, with_desc: bool = False) -> str:
            hour_string = HOUR_SPLIT.replace(SPECIAL_CHARACTER, hour)
            with location.open("r", encoding="utf-8") as f:
                # TODO: MAKE IT ADD FROM THE NEXT HOUR UP, SO THE TASK ARE ORDERED
                text = f.read()
                last_index = text.find(hour_string) + len(hour_string)
                previous_text = text[:last_index]
                rest_text = text[last_index:]
                return (
                    previous_text
                    + "\n"
                    + self._create_task_text(with_desc=with_desc)
                    + rest_text
                )

        new_text_start = add_task(self.start_time, with_desc=True)
        with location.open("w", encoding="utf-8") as f:
            f.write(new_text_start)

        new_text_end = add_task(self.end_time)
        with location.open("w", encoding="utf-8") as f:
            f.write(new_text_end)

    def set_calendar_location(self, path: Path) -> None:
        self.calendar_location = path
        self._save_in_calendar(path)


class TimeAllocation(Task):
    def __init__(
        self,
        name: str,
        start_time: str,
        end_time: str,
        calendar_location: Path | None,
        description: str | None = None,
    ):
        self.name = name
        self.description = description
        self.start_time = start_time
        self.end_time = end_time

        if calendar_location:
            self._save_in_calendar(calendar_location)

    def _create_task_text(self, *, with_desc: bool = False):
        tt = TASK_REGION.replace(SPECIAL_CHARACTER, self.name)
        if with_desc:
            tt += "\n"
        return tt

    def _save_in_calendar(self, location: Path):
        return super()._save_in_calendar(location)


class CalendarEntry:
    def __init__(self, date: datetime | None = None) -> None:
        self.date = datetime.now() if date is None else date
        self.year = self.date.year
        self.month = self.date.month
        self.day = self.date.day

        self.tasks: list[Task | TimeAllocation] = []
        self.location = (
            Path(CWD)
            / CALENDAR_LOCATION
            / str(self.year)
            / self.month_to_str()
            / self.day_to_str()
        )
        self.location.parent.mkdir(parents=True, exist_ok=True)

    def month_to_str(self):
        # TODO: Search which is the default python way to make str into a default length and default value 0
        return str(self.month) if not str(self.month) == "3" else "03"

    def day_to_str(self):
        # TODO: Search which is the default python way to make str into a default length and default value 0
        return str(self.day) + ".md"

    def _write_base_day(self):
        with self.location.open("w", encoding="utf-8") as f:
            for hour in get_hours():
                f.write(HOUR_SPLIT.replace(SPECIAL_CHARACTER, hour))
                f.write("\n")

    def _allocate_time_entry(self, obj: Task | TimeAllocation):
        if int(obj.end_time) < int(obj.start_time):
            ce_date = datetime.now() + timedelta(days=1)
            ce = CalendarEntry(date=ce_date)
            try:
                obj.set_calendar_location(ce.location)
            except FileNotFoundError:
                ce._write_base_day()
                obj.set_calendar_location(ce.location)

        self.tasks.append(obj)

    def save_task(
        self, task_name: str, description: str, start_time: str, end_time: str
    ):
        task = Task(
            name=task_name,
            description=description,
            start_time=start_time,
            end_time=end_time,
            calendar_location=self.location,
        )
        self._allocate_time_entry(task)

    def save_time_alloc(
        self,
        time_alloc_name,
        start_time: str,
        end_time: str,
        description: str | None = None,
    ):
        time_alloc = TimeAllocation(
            name=time_alloc_name,
            description=description,
            start_time=start_time,
            end_time=end_time,
            calendar_location=self.location,
        )
        self._allocate_time_entry(time_alloc)


def main():
    ce = CalendarEntry()
    ce._write_base_day()
    # ce.save_task("task_1", "test1", "9", "12")
    # ce.save_task("task_2", "test2", "9", "12")
    ce.save_time_alloc("sleep", "22", "5")


if __name__ == "__main__":
    main()
