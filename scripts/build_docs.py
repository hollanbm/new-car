"""Build navigation and the active comparison from the canonical model tables."""

import re
from pathlib import Path
from urllib.parse import quote


def generate(docs: Path) -> None:
    reports = docs / "investigations"
    home = ["# Vehicle rankings", "", '<div class="grid cards" markdown>', ""]
    index = ["# Investigations", "", "Reports include active and archived vehicles."]
    active = []
    archived = []
    seen = set()
    for model in sorted((docs / "models").glob("*.md")):
        link = f"models/{quote(model.name)}"
        count = 0
        section = ""
        index.extend(["", f"## [{model.stem}](../{link})", ""])
        previous = 100
        for line in model.read_text().splitlines():
            if line.startswith("## "):
                section = line[3:]
                continue
            if section not in ("Rankings", "Archive") or not line.startswith("| "):
                continue
            if line.startswith("| Make |"):
                continue
            cells = [v.strip() for v in re.split(r"(?<!\\)\|", line.strip("|"))]
            make, name, trim, vin, price, offer, detail, seller, payment, score = cells
            identity = seller.partition("](")[2] if vin == "—" else vin
            if identity in seen:
                raise ValueError(f"Duplicate inventory entry {identity}")
            seen.add(identity)
            if vin != "—":
                report = reports / f"{vin}.md"
                if (
                    f"](../investigations/{vin}.md)" not in detail
                    or f"](../{link})" not in report.read_text()
                ):
                    raise ValueError(f"Incorrect report link for {vin}")
                title = report.read_text().splitlines()[0].removeprefix("# ")
                index.append(f"- [{title}]({report.name}) · {section}")
            points = int(score.removesuffix("*"))
            if section == "Rankings":
                if not 1 <= points <= previous:
                    raise ValueError(f"Invalid score or ranking order in {model}")
                previous = points
                count += 1
            detail = detail.replace("](../", "](").replace("](#", f"]({link}#")
            row = (
                f"| **{score}** | [{make} {name}]({link})<br>{trim} "
                f"| {price} | {offer} | {payment} | {detail} | {seller} |"
            )
            listings = active if section == "Rankings" else archived
            listings.append((points, row))
        home.extend([f"-   **[{model.stem}]({link})** · {count} active", ""])
    home.extend(["</div>", "", "## Active listings", ""])
    headers = [
        "| Score | Vehicle | Asking | Opening offer | Monthly | Findings | Listing |",
        "|---:|---|---:|---:|---:|---|---|",
    ]
    if active:
        home.extend(headers)
        home.extend(row for _, row in sorted(active, reverse=True, key=lambda x: x[0]))
    else:
        home.append("No active listings.")
    home.extend(
        [
            "",
            r"\* Outstanding checks remain. Open the findings before making an offer.",
            "",
            (
                "Offers include mandatory dealer fees and exclude government charges. "
                "Payments assume $25,000 down, 6% sales tax and 5% APR over 60 months. "
                "[How scores and costs work](methodology.md)"
            ),
        ]
    )
    if archived:
        home.extend(["", "## Archive", "", *headers])
        home.extend(
            row for _, row in sorted(archived, reverse=True, key=lambda x: x[0])
        )
    (docs / "index.md").write_text("\n".join(home) + "\n")
    (reports / "index.md").write_text("\n".join(index) + "\n")


if __name__ == "__main__":
    generate(Path("docs"))
