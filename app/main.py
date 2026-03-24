import os
from datetime import datetime
from pathlib import Path

from app.calendar_syntax.day import HOUR_SPLIT, TASK_REGION, SPECIAL_CHARACTER

CALENDAR_LOCATION = "calendar_test"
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
        location: Path | None,
    ):
        self.name = name
        self.description = description
        self.start_time = start_time
        self.end_time = end_time

        if location:
            self._save(location)

    def _create_task_text(self, *, with_desc: bool = False):
        tt = TASK_REGION.replace(SPECIAL_CHARACTER, self.name)
        if with_desc:
            tt += self.description + "\n"
        return tt

    def _save(self, location: Path):
        def add_task(hour: str, with_desc: bool = False) -> str:
            hour_string = HOUR_SPLIT.replace(SPECIAL_CHARACTER, hour)
            with location.open("r", encoding="utf-8") as f:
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


class CalendarEntry:
    def __init__(self) -> None:
        self.now = datetime.now()
        self.year = self.now.year
        self.month = self.now.month
        self.day = self.now.day

        self.tasks: list[Task] = []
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

    def save_task(self, start_time: str, end_time: str):
        self.tasks.append(
            Task(
                name="task1",
                description="test 1",
                start_time=start_time,
                end_time=end_time,
                location=self.location,
            )
        )


def main():
    ce = CalendarEntry()
    ce._write_base_day()
    ce.save_task("9", "12")


if __name__ == "__main__":
    main()
