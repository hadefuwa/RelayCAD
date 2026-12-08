# Using the command line

The **COMMAND >>** box at the bottom of the window lets you start a tool by typing
its name, or place points with exact sizes instead of clicking. You never have to
use it: every common job is also in the menus and toolbars.

The blue text next to the box says what the current tool expects next.

## Full list of commands

Press **F1** in RelayCAD (or **Help > Keyboard shortcuts and commands**). The window
lists every command with its short forms and has a search box.

## Starting a tool

Click in the box, type the command and press **Enter**.

| Type | Does |
|---|---|
| `L` or `LINE` | Line |
| `REC` | Rectangle |
| `CIRCLE` | Circle |
| `PL` | Polyline |
| `T` or `TEXT` | Text |
| `M` or `MOVE` | Move |
| `CO` or `COPY` | Copy |
| `RO` or `ROTATE` | Rotate |
| `TR` or `TRIM` | Trim |
| `DI` or `DIST` | Measure a distance |
| `U` or `UNDO` | Undo |
| `ZG` | Show the whole drawing |

## Drawing to exact sizes

Press Enter after each line. Values are in the drawing's current unit. Use a dot for
decimals (`12.5`).

**A line 50 long, going right**

1. `L`
2. `100,50` (start point: x,y)
3. `@50,0` (50 to the right of the start, 0 up)

**A rectangle 40 wide and 20 high**

1. `REC`
2. `100,50` (first corner)
3. `40,20` (width,height)

**A circle**

1. `CIRCLE`
2. `100,50` (centre)
3. `10` (radius, or diameter if the circle tool is set to diameter)

## Ways to give the next point of a line

| Type | Meaning |
|---|---|
| `@30,10` | 30 right and 10 up from the last point |
| `50<90` | length 50 at 90 degrees (0 = right, 90 = up) |
| `50` | length 50 towards the mouse pointer (with ORTHO on: straight) |
| `150;80` | the exact position x = 150, y = 80 |

For the **first** point type `x,y`. For an exact position **after** the first point
use a semicolon (`150;80`): with a comma, `150,80` is read as the length 150.80.

To close a polyline type `C`. **Esc** cancels.
