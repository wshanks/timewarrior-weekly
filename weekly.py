#!/usr/bin/env python3
import dataclasses
import datetime
import json
import sys

FIRST_WEEK_DAY = 5  # Saturday


@dataclasses.dataclass
class WeekCounter:
    end: datetime.date
    time: datetime.timedelta = datetime.timedelta(0)


@dataclasses.dataclass
class Interval:
    start: datetime.datetime
    end: datetime.datetime

    @property
    def duration(self):
        return self.end - self.start

def read_json():
    if len(sys.argv) > 1:
        with open(sys.argv[1], "r") as file_:
            data = file_.read().splitlines()
    else:
        data = sys.stdin.read().splitlines()
    line = None
    for line, value in enumerate(data):
        if not value:
            break
    if line is None:
        return
    data = json.loads("".join(data[line:]))

    return data


def parse_dt(x):
    return datetime.datetime.strptime(x, "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.UTC)


def make_dates(interval):
    start = parse_dt(interval["start"])
    if "end" in interval:
        end = parse_dt(interval["end"])
    else:
        end = datetime.datetime.now(datetime.UTC)
    return Interval(start=start, end=end)


def week_boundary(day):
    # Interpret each midnight in the system's local zone for that date.
    # Keep interval arithmetic in UTC so a repeated hour counts twice.
    return datetime.datetime.combine(day, datetime.time()).astimezone(datetime.UTC)


def split_interval(interval, end):
    intervals = []
    start = interval.start
    while True:
        boundary = week_boundary(end)
        if interval.end <= boundary:
            intervals.append(WeekCounter(end=end, time=interval.end - start))
            return intervals

        # A gap between entries can leave whole weeks with no time.
        if start < boundary:
            intervals.append(WeekCounter(end=end, time=boundary - start))
            start = boundary
        else:
            intervals.append(WeekCounter(end=end))
        end += datetime.timedelta(days=7)


def main():
    data = read_json()
    data = [make_dates(d) for d in data]

    start = data[0].start.astimezone().date()
    days_to_end_week = ((FIRST_WEEK_DAY - start.weekday()) % 7) or 7
    end_week = start + datetime.timedelta(days=days_to_end_week)
    weeks = [WeekCounter(end=end_week)]
    for interval in data:
        splits = split_interval(interval, weeks[-1].end)
        for split in splits:
            if split.end == weeks[-1].end:
                weeks[-1].time += split.time
            else:
                weeks.append(split)

    for week in weeks:
        date = (week.end - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
        days = week.time.total_seconds() / 60 / 60
        print(f"Week ending {date}: {days:0.1f} hours")


if __name__ == "__main__":
    main()
