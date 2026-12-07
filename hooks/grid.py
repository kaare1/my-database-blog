"""Render fenced grid blocks as responsive SVG diagrams."""

import re
from html import escape


GRID_FENCE = re.compile(
    r"^[ \t]*```grid[ \t]*\r?\n(.*?)^[ \t]*```[ \t]*$",
    re.MULTILINE | re.DOTALL,
)
GRID_LINE_HALF_WIDTH = 0.025


def render_grid(source):
    """Render a rectangular grid and optional path as SVG."""
    rows = []
    path = []
    for line in source.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("path:"):
            path = [
                tuple(map(int, point.split(",")))
                for point in line[len("path:") :].split()
            ]
        else:
            rows.append(line.split())

    if not rows:
        raise ValueError("grid block must contain at least one row")

    columns = len(rows[0])
    if columns == 0 or any(len(row) != columns for row in rows):
        raise ValueError("grid rows must all contain the same number of cells")

    height = len(rows)
    if any(
        column < 1 or column > columns or row < 1 or row > height
        for column, row in path
    ):
        raise ValueError("path coordinates must refer to cells in the grid")

    grid_lines = []
    for column in range(columns + 1):
        x = column
        if column == 0:
            x = GRID_LINE_HALF_WIDTH
        elif column == columns:
            x = columns - GRID_LINE_HALF_WIDTH
        grid_lines.append(
            "M {} {} V {}".format(
                x, GRID_LINE_HALF_WIDTH, height - GRID_LINE_HALF_WIDTH
            )
        )
    for row in range(height + 1):
        y = row
        if row == 0:
            y = GRID_LINE_HALF_WIDTH
        elif row == height:
            y = height - GRID_LINE_HALF_WIDTH
        grid_lines.append(
            "M {} {} H {}".format(
                GRID_LINE_HALF_WIDTH, y, columns - GRID_LINE_HALF_WIDTH
            )
        )

    cells = []
    for row_index, row in enumerate(rows):
        for column_index, cell in enumerate(row):
            cell_class = "cell-obstacle" if cell == "#" else "cell-empty"
            cells.append(
                '<rect class="{}" x="{}" y="{}" width="1" height="1"/>'.format(
                    cell_class, column_index, row_index
                )
            )

    path_markup = ""
    if path:
        points = " ".join(
            "{},{}".format(column - 0.5, row - 0.5) for column, row in path
        )
        path_markup = '<polyline class="path" points="{}"/>'.format(points)
        column, row = path[0]
        path_markup += (
            '<circle class="start" cx="{}" cy="{}" r="0.16"/>'.format(
                column - 0.5, row - 0.5
            )
        )

    label = escape("{} by {} grid".format(columns, height), quote=True)
    return (
        '<div class="grid-diagram"><svg viewBox="0 0 {} {}" '
        'role="img" aria-label="{}">'
        '{}{}<path class="lines" d="{}"/></svg></div>'
    ).format(
        columns,
        height,
        label,
        "".join(cells),
        path_markup,
        " ".join(grid_lines),
    )


def on_page_markdown(markdown, **kwargs):
    """Replace each fenced grid block on a page with its SVG diagram."""
    return GRID_FENCE.sub(lambda match: render_grid(match.group(1)), markdown)
