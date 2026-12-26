"""Capture only anonymous public fields. Never infer final standings from samples."""
import datetime as dt
import json
import math
import re
import urllib.error
import urllib.request
from pathlib import Path

from board import draw

SITE = "https://space.domij.info"
ROOT = Path(__file__).resolve().parent
WORLD = "612d1c02ad852a9cda7717959c4b7233"


def fetch(path):
    request = urllib.request.Request(SITE + path, headers={"User-Agent": "SpaceY-Season-Records/1.0"})
    with urllib.request.urlopen(request, timeout=25) as response:
        return json.loads(response.read(10_000_000))


def iso(epoch):
    return dt.datetime.fromtimestamp(epoch, dt.UTC).isoformat().replace("+00:00", "Z")


def integer(n):
    if type(n) is not int or n < 0:
        raise ValueError("Invalid counter")
    return n


def standings(rows, names=False):
    result = []
    for row in rows:
        if not re.fullmatch(r"co-sim-[0-9]+", row["id"]):
            raise ValueError("Unexpected company ID")
        item = {"id": row["id"], "rank": None if row["rank"] is None else integer(row["rank"])}
        for key in ("gain", "nev"):
            value = row[key]
            if value is not None and (type(value) not in (float, int) or not math.isfinite(value)):
                raise ValueError("Invalid score")
            item[key] = value
        if names:
            item["name"] = str(row["name"])[:80]
            for key in ("vehicles", "lost", "orbit"):
                item[key] = integer(row[key])
        result.append(item)
    return result


def save(relative, data):
    out = ROOT / relative
    encoded = json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"
    if out.exists() and out.read_text() != encoded:
        raise ValueError(f"Refusing to rewrite {relative}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(encoded)


def actions(schema):
    blocked = set(schema["unsupported_action_kinds"])
    allowed = {item["kind"] for item in schema["actions"]} - blocked
    if len(allowed | blocked) != schema["actions_count"]:
        raise ValueError("Inconsistent action list")
    lines = ["# Action catalog", "", "Generated from the [live schema](" + SITE + "/v1/schema). "
             "Eligibility still depends on hardware, location, funding and the active scenario. "
             "Check the field definitions in the schema and read the execution receipt.", ""]
    for group, label in ((allowed, "Available to submit"), (blocked, "Unavailable")):
        lines.extend([f"## {label} ({len(group)})", ""])
        for name in sorted(group):
            if not re.fullmatch("[a-z0-9_]+", name):
                raise ValueError("Unexpected action kind")
            lines.append("- `" + name + "`")
        lines.append("")
    (ROOT / "ACTIONS.md").write_text("\n".join(lines))


def main():
    event = fetch("/v1/event")
    if event["world"] != WORLD or event["default_match_ticks"] is not None:
        raise ValueError("Unexpected world")
    frame = fetch("/live/feed/frame")
    season = frame["clock"]["season"]
    n = integer(season["n"])
    if n != event["season"] or frame["clock"]["open"] is not True:
        raise ValueError("Season changed during recording. Retry.")
    now = dt.datetime.now(dt.UTC)
    tick = integer(frame["tick"])
    folder = f"seasons/{n:04d}"
    save(folder + "/calendar.json", {"season": n, "start_tick": integer(season["start_tick"]),
                                   "opens": iso(season["started_at"]), "closes": iso(season["ends_at"])})
    record = {"season": n, "tick": tick, "observed": iso(int(now.timestamp())),
              "status": "provisional", "standings": standings(frame["ladder"], names=True)}
    sample = f"{folder}/samples/{now:%Y-%m-%dT%H}Z.json"
    if not (ROOT / sample).exists():
        save(sample, record)
    actions(fetch("/v1/schema"))
    try:
        history = fetch("/v1/seasons")
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        if n > 1:
            print("::warning::Official season results endpoint is unavailable")
        return
    if history["world"] != WORLD:
        raise ValueError("Mismatched archive")
    for closed in history["closed"]:
        number = integer(closed["season"])
        if not 0 < number < n:
            raise ValueError("Unexpected closed season")
        save(f"seasons/{number:04d}/final.json", {"season": number, "status": "final",
             "next_season_tick": integer(closed["tick"]), "standings": standings(closed["standings"])})


if __name__ == "__main__":
    main()
    draw(ROOT)
