import re


TREE_LINE_RE = re.compile(r"^(?P<element_type>.+?) \(Level (?P<level>\d+)\): (?P<text>.*)$")


def parse_tree_line(line):
    stripped = line.strip()
    match = TREE_LINE_RE.match(stripped)
    if not match:
        raise ValueError(f"Unrecognized tree line format: {stripped}")

    return (
        match.group("element_type"),
        match.group("text"),
        int(match.group("level")),
    )
