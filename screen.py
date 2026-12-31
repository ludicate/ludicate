"""Redraws the small commit screen in the picture and sets the window's season: python3 screen.py counts.json banner.svg"""
import json
import re
import sys
from datetime import datetime, timedelta, timezone

COLOURS = ("#1b2f28", "#1f5a3a", "#2f8a52", "#46b873", "#8cf0ae")
# The first box has to stand where draw() puts it, so a screen that was moved in the drawing stops the run.
SCREEN = re.compile(r'<g id="commits">(?=<rect x="109" y="55" )(?:<rect x="\d{3}" y="\d{2}" width="3" height="3" fill="#[0-9a-f]{6}"/>){0,28}</g>')

SEASONS = ("winter", "spring", "summer", "autumn")
WINDOW = re.compile(r'(?<=<g id="window" class=")(?:winter|spring|summer|autumn)(?=">)')


def season(today):
    """Gives the season of the month: winter from December, spring from March, summer from June, autumn from September."""
    return SEASONS[today.month % 12 // 3]


def shown_days(today):
    """Gives the days from a Monday up to yesterday, in four calendar weeks."""
    last = today - timedelta(days=1)
    first = last - timedelta(days=last.weekday() + 21)
    return [first + timedelta(days=n) for n in range((last - first).days + 1)]


def read_counts(answer, days):
    """Gives one count per day, and stops when a day is missing or all of them are zero."""
    try:
        weeks = answer["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
        by_day = {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]}
    except (KeyError, TypeError):
        sys.exit("GitHub's answer has another form, so the old picture stays")
    counts = [by_day.get(day.isoformat()) for day in days]
    if any(type(n) is not int or n < 0 for n in counts):
        sys.exit("GitHub's answer misses a day, so the old picture stays")
    if not any(counts):
        sys.exit("Every day is zero, so the old picture stays")
    return counts


def draw(counts):
    """Draws a column per week with Monday on top, brighter for a busier day."""
    most, boxes = max(counts), ""
    for n, count in enumerate(counts):
        level = min(4, 1 + int(3.99 * (count / most) ** .6)) if count else 0
        boxes += f'<rect x="{109 + n // 7 * 4}" y="{55 + n % 7 * 4}" width="3" height="3" fill="{COLOURS[level]}"/>'
    return f'<g id="commits">{boxes}</g>'


def main():
    """Puts the new screen and the season in the picture and leaves every other character alone."""
    source, picture = sys.argv[1:]
    with open(source, encoding="utf-8") as f:
        answer = json.load(f)
    with open(picture, encoding="utf-8", newline="") as f:
        old = f.read()
    if old.count('id="commits"') != 1 or len(SCREEN.findall(old)) != 1:
        sys.exit("The picture doesn't have exactly one commit screen in its place, so it stays as it is")
    if old.count('id="window"') != 1 or len(WINDOW.findall(old)) != 1:
        sys.exit("The picture doesn't have exactly one window with a season, so it stays as it is")
    today = datetime.now(timezone.utc).date()
    counts = read_counts(answer, shown_days(today))
    new = WINDOW.sub(season(today), SCREEN.sub(lambda _: draw(counts), old))
    if new != old:
        with open(picture, "w", encoding="utf-8", newline="") as f:
            f.write(new)


if __name__ == "__main__":
    main()
