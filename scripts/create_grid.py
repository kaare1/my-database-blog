"""Read two-dimensional grids from Markdown ``grid`` code blocks."""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import List


Grid = List[List[str]]

GRID_BLOCK_PATTERN = re.compile(
    r"^[ \t]{0,3}```grid[ \t]*\r?\n(.*?)^[ \t]{0,3}```[ \t]*$",
    re.MULTILINE | re.DOTALL,
)


def parse_markdown_grids(markdown: str) -> List[Grid]:
    """Return each rectangular grid found in Markdown ``grid`` fences."""
    grids = []
    for block_number, match in enumerate(GRID_BLOCK_PATTERN.finditer(markdown), 1):
        rows = [line.split() for line in match.group(1).splitlines() if line.strip()]
        if not rows:
            raise ValueError("grid block {} is empty".format(block_number))

        width = len(rows[0])
        for row_number, row in enumerate(rows, 1):
            if len(row) != width:
                raise ValueError(
                    "grid block {} row {} has {} cells; expected {}".format(
                        block_number, row_number, len(row), width
                    )
                )
        grids.append(rows)
    return grids


def create_markdown_grid(width: int, height: int) -> str:
    """Return a fenced Markdown grid with the requested dimensions."""
    if width < 1 or height < 1:
        raise ValueError("width and height must be positive integers")

    row = " ".join("." for _ in range(width))
    rows = "\n".join(row for _ in range(height))
    return "```grid\n{}\n```".format(rows)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate Markdown grids or extract grids from a Markdown file."
    )
    parser.add_argument(
        "markdown_file",
        type=Path,
        nargs="?",
        help="Markdown file to read and convert to JSON",
    )
    parser.add_argument("--width", type=int, help="grid width when generating")
    parser.add_argument("--height", type=int, help="grid height when generating")
    args = parser.parse_args()

    if args.width is not None or args.height is not None:
        if args.width is None or args.height is None:
            parser.error("--width and --height must be provided together")
        if args.markdown_file is not None:
            parser.error("do not provide a Markdown file when generating a grid")
        try:
            print(create_markdown_grid(args.width, args.height))
        except ValueError as error:
            parser.error(str(error))
        return 0

    if args.markdown_file is None:
        parser.error("provide a Markdown file or both --width and --height")

    try:
        markdown = args.markdown_file.read_text(encoding="utf-8")
        grids = parse_markdown_grids(markdown)
        if not grids:
            parser.error("no ```grid``` blocks found in {}".format(args.markdown_file))
    except (OSError, UnicodeError, ValueError) as error:
        print("create_grid.py: {}".format(error), file=sys.stderr)
        return 1

    json.dump(grids, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
