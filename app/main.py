import os
from datetime import datetime
from pathlib import Path

CALENDAR_LOCATION = "calendar_test"

CWD = os.getcwd()


def get_hours():
    return [str(x) for x in range(24)]


class CalendarEntry:
    def __init__(self) -> None:
        self.now = datetime.now()
        self.year = self.now.year
        self.month = self.now.month
        self.day = self.now.day

        self.tasks = []
        self.location = (
            Path(CWD)
            / CALENDAR_LOCATION
            / str(self.year)
            / self.month_to_str()
            / (str(self.day) + ".md")
        )
        self.location.parent.mkdir(parents=True, exist_ok=True)

    def month_to_str(self):
        # TODO: Search which is the default python way to make str into a default length and default value 0
        return str(self.month) if not str(self.month) == "3" else "03"

    def _write_base_day(self):
        with self.location.open("w", encoding="utf-8") as f:
            for hour in get_hours():
                f.write(hour)
                f.write("\n")


def main():
    ce = CalendarEntry()
    ce._write_base_day()


if __name__ == "__main__":
    main()
