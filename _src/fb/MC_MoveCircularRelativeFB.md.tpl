## How it works

Moves the TCP on a **circular arc** like {{fb MC_MoveCircularAbsoluteFB}}, but `AuxPoint` and
`EndPoint` are **distances** from the start of the arc (the current position, or the target of the
motion before it in the buffer). The same arc can so be repeated at any place.

- `ReferenceType` decides in which coordinate system the values apply:
  - `TOOL` (default): in the tool coordinate system of `ToolNo` – "move 50 mm along the tool axis".
    `FrameNo` is ignored.
  - `FRAME`: in the frame `FrameNo` – "move 50 mm up in the table frame".
- `CircMode` chooses how the circle is defined with `AuxPoint` (the robot supports at least one):

  | `CircMode` | `AuxPoint` is ... | end of the arc |
  |---|---|---|
  | `BORDER` (default) | a point on the arc between start and end | `EndPoint` |
  | `CENTER` | the centre of the circle | `EndPoint` |
  | `CENTER_WITH_ANGLE` | the centre of the circle | `Angle` [°] from the start, in the plane `CircPlane` |
  | `RADIUS` | a vector whose length is the radius; the plane follows the right-hand rule | `EndPoint` |

- `PathChoice` chooses the direction (clockwise / counterclockwise) where it is not given by the
  points.
- `Tolerance` [mm] (`CENTER`): start, end and auxiliary point must have the same distance from the
  centre; small differences up to this tolerance are evened out by the robot, larger ones give an
  error.
- Speed, buffering, blending, `ConfigMode` / `TurnMode`: as for every motion block, see
  [Motion parameters](Concepts-MotionParameters).

<!-- parameters -->

## Examples

<!-- st Half -->
Half.ParCmd.ReferenceType := ReferenceType.FRAME;  // half circle, diameter 100 mm, in the frame
Half.ParCmd.CircMode      := CircMode.BORDER;
Half.ParCmd.AuxPoint.X    := 50.0;
Half.ParCmd.AuxPoint.Y    := 50.0;
Half.ParCmd.EndPoint.X    := 100.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveCircularRelativeFB
from srci.types import CircMode, ReferenceType

half = MC_MoveCircularRelativeFB()               # half circle, diameter 100 mm, in the frame
half.ParCmd.ReferenceType = ReferenceType.FRAME
half.ParCmd.CircMode = CircMode.BORDER
half.ParCmd.AuxPoint.X, half.ParCmd.AuxPoint.Y = 50.0, 50.0
half.ParCmd.EndPoint.X = 100.0
client.execute(half, timeout=60.0)
```

## See also

{{fb MC_MoveCircularAbsoluteFB}} · {{fb MC_MoveLinearRelativeFB}}
