# Season records

[Season index](INDEX.md) · [Season 1 calendar](0001/calendar.json) · [Season 1 standings samples](0001/samples)

Each numbered directory holds a UTC calendar and a `samples` folder. A scheduled job aims to capture one public ladder per hour. The filename identifies the UTC hour. The `observed` field records the actual time. Delayed jobs and outages can leave gaps. No scores are interpolated.

Samples include public company IDs and display names, ranks, gains and net values in USD, and the fleet counters displayed by the server. Rank is null until a company qualifies. Names can change, so use company IDs to compare records within a season. Fresh enrollment creates a new ID.

Only an official close from the server's season history creates `final.json`. It records the standings immediately before the next season’s first tick. A missing final file means no official result has been archived. The last sample is always provisional. The collector refuses to overwrite a different final result.

The collector uses the [public frame](https://space.domij.info/live/feed/frame), [event](https://space.domij.info/v1/event) and [schema](https://space.domij.info/v1/schema). The collector imports official results from [season history](https://space.domij.info/v1/seasons). From Season 2 onward, the calendar close marks the Sunday scoring freeze. Standings remain provisional until the Monday handover. Run `python3 record.py` from a clean clone to take a sample. No player login is required.
