# Create Grid

Use this skill to generate two-dimensional Markdown grids and extract grids
from Markdown posts.

## Input format

Put each grid in a fenced code block labeled `grid`. Separate cell values with
whitespace; each non-empty line is one row. All rows in a grid must have the
same number of cells.

````markdown
```grid
. . #
. S .
```
````

Multiple `grid` blocks in one Markdown file are supported. Cell values are
preserved as strings.

## Run

### Generate a grid

```console
python scripts\create_grid.py --width 8 --height 8
```

This prints a fenced `grid` block with the requested number of columns and
rows, filled with `.` cells. Paste the output into a post to have the site
render it as a square-cell grid.

### Extract grids from a post

```console
python scripts\create_grid.py docs\posts\empty-grid.md
```

This prints a JSON array containing one two-dimensional array per grid.
An empty grid, a non-rectangular grid, or a Markdown file without a `grid`
block is reported as an error.
