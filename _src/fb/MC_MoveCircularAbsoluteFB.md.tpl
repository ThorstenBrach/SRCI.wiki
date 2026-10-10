## How it works

Moves the TCP on a **circular arc** from the current position to `ParCmd.EndPoint`. End point and
auxiliary point are absolute positions in the frame `FrameNo`.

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
- `OriMode` chooses how the orientation changes along the arc.
- Speed, buffering, blending, `ConfigMode` / `TurnMode`: as for every motion block, see
  [Motion parameters](Concepts-MotionParameters).

<!-- parameters -->

## Examples

### Structured Text

```iecst
Arc.ParCmd.CircMode := CircMode.BORDER;
Arc.ParCmd.AuxPoint := ArcMiddle;      // taught point on the arc
Arc.ParCmd.EndPoint := ArcEnd;
Arc.ParCmd.FrameNo  := 1;
Arc(Execute := DoArc, AxesGroup := AxesGroup);
```

### Python

```python
from srci.fb import MC_MoveCircularAbsoluteFB
from srci.types import CircMode

arc = MC_MoveCircularAbsoluteFB()
arc.ParCmd.CircMode = CircMode.BORDER
arc.ParCmd.AuxPoint = middle      # RobotCartesianPosition, e.g. taught
arc.ParCmd.EndPoint = end
client.execute(arc, timeout=60.0)
```

## See also

{{fb MC_MoveCircularRelativeFB}} · {{fb MC_MoveLinearAbsoluteFB}}
