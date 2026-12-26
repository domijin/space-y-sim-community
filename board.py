"""Render recorded standings without introducing Markdown from company names."""
import json


def draw(root):
    index = ["# Seasons", "", "| Season | Standings | Status |", "| --- | --- | --- |"]
    for folder in sorted((root / "seasons").glob("[0-9][0-9][0-9][0-9]"), reverse=True):
        final = folder / "final.json"
        samples = sorted((folder / "samples").glob("*.json"))
        if not final.exists() and not samples:
            continue
        source = final if final.exists() else samples[-1]
        data = json.loads(source.read_text())
        status = "Final" if final.exists() else "Provisional"
        index.append(f"| {int(folder.name)} | [View standings]({folder.name}/) | {status} |")
        lines = [f"# Season {int(folder.name)} · {status}", ""]
        if final.exists():
            lines.append(f"Official closing standings before tick {data['next_season_tick']:,}.")
        else:
            lines.append(f"Observed at {data['observed']} on tick {data['tick']:,}. No official closing result has been archived.")
        lines += ["", f"[Source record]({source.relative_to(folder)})", ""]
        if samples:
            lines += [f"[Hourly samples](samples/) · {len(samples)} recorded", ""]
        lines += ["| Rank | Company | Gain (USD) | Net value (USD) |", "| ---: | --- | ---: | ---: |"]
        for row in data["standings"]:
            rank = row["rank"] or "Unranked"
            name = "".join(c if c.isalnum() or c == " " else f"&#{ord(c)};" for c in row.get("name", ""))
            company = f"{name} (`{row['id']}`)" if name else row["id"]
            gain, nev = ("—" if row[key] is None else f"{row[key]:,.2f}" for key in ("gain", "nev"))
            lines.append(f"| {rank} | {company} | {gain} | {nev} |")
        (folder / "README.md").write_text("\n".join(lines) + "\n")
    (root / "seasons/INDEX.md").write_text("\n".join(index) + "\n")
