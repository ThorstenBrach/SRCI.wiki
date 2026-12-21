## How it works

Moves the TCP on a **circular arc** from the start of the motion (the current position, or the
target of the motion before it in the buffer) to the end of the arc. The circle is defined by the
start, `AuxPoint` and either `EndPoint` or `Angle`. All points are absolute positions in the frame
`FrameNo` with the tool `ToolNo`.

**When to use it:** for round contours – gluing or deburring along an edge, moving around a round
part, a quarter turn around a fixture. Related blocks:

- {{fb MC_MoveCircularRelativeFB}}: the same arc, points given as distances from the start.
- {{fb MC_MoveCircularCamFB}}: the arc with an output switched at a point of it.
- {{fb MC_MoveLinearAbsoluteFB}}: straight line; several short lines with blending also give a
  curve.

**Circle modes:** `CircMode` sets the meaning of `AuxPoint`. A robot supports at least one mode;
`BORDER` (default) is the most common.

{{figure am_circle_modes}}

- `BORDER`: `AuxPoint` is a point on the arc between start and `EndPoint` – three taught points
  are enough. Choose the three points far apart; points close together make the circle uncertain.
- `CENTER`: `AuxPoint` is the centre, the arc ends at `EndPoint`. Start, end and centre do not
  fix the direction – `PathChoice` (`CLOCKWISE` / `COUNTERCLOCKWISE`) chooses it. `Tolerance` [mm]
  allows small differences between the distances start–centre and end–centre; the robot evens them
  out, larger ones give an error.
- `CENTER_WITH_ANGLE`: `AuxPoint` is the centre, the arc runs `Angle` [°] (positive) from the
  start in the plane `CircPlane` (`XY_PLANE`, `XZ_PLANE`, `YZ_PLANE` of the frame) and in the
  direction `PathChoice`. `EndPoint` is ignored. Use it for exact angles and full circles.
- `RADIUS`: `AuxPoint` is a vector; its length is the radius and it stands perpendicular on the
  plane of the circle (right-hand rule gives the direction).

**Behavior over time:** like every buffered motion block, see
[Function block behavior](Concepts-FunctionBlockBehavior).

**Important parameters:** `OriMode` decides how the orientation changes along the arc – `PATH`
keeps it constant relative to the path (e.g. a glue nozzle always tangential). Speed, `MoveTime`,
blending and `ConfigMode` / `TurnMode` of `EndPoint`: see
[Motion parameters](Concepts-MotionParameters).

**Pitfalls:** the start of the arc is not a parameter – it is where the robot is, or the target
of the motion before it. Teach the start point together with the arc. A full circle cannot be
described with `BORDER` or `CENTER`, because start and end would be the same point; use
`CENTER_WITH_ANGLE` (the largest allowed angle is up to the robot). Which modes a robot supports:
see the vendor pages.

<!-- parameters -->

## Examples

<!-- st Arc -->
Arc.ParCmd.CircMode := CircMode.BORDER;
Arc.ParCmd.AuxPoint := ArcMiddle;      // taught point on the arc
Arc.ParCmd.EndPoint := ArcEnd;
Arc.ParCmd.FrameNo  := 1;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveCircularAbsoluteFB
from srci.types import CircMode, CircPlane, PathChoice

arc = MC_MoveCircularAbsoluteFB()
arc.ParCmd.CircMode = CircMode.BORDER
arc.ParCmd.AuxPoint = middle      # RobotCartesianPosition, e.g. taught
arc.ParCmd.EndPoint = end
client.execute(arc, timeout=60.0)

full = MC_MoveCircularAbsoluteFB()  # full circle around a centre, in the XY plane of the frame
full.ParCmd.CircMode = CircMode.CENTER_WITH_ANGLE
full.ParCmd.AuxPoint = centre
full.ParCmd.Angle = 360.0
full.ParCmd.CircPlane = CircPlane.XY_PLANE
full.ParCmd.PathChoice = PathChoice.COUNTERCLOCKWISE
client.execute(full, timeout=60.0)
```

### C++

```cpp
MC_MoveCircularAbsoluteFB arc;
arc.ParCmd.CircMode = CircMode::BORDER;
arc.ParCmd.AuxPoint = middle;        // RobotCartesianPosition, e.g. taught
arc.ParCmd.EndPoint = end;
client.execute(arc, 60.0);

MC_MoveCircularAbsoluteFB full;      // full circle around a centre, in the XY plane of the frame
full.ParCmd.CircMode = CircMode::CENTER_WITH_ANGLE;
full.ParCmd.AuxPoint = centre;
full.ParCmd.Angle = 360.0F;
full.ParCmd.CircPlane = CircPlane::XY_PLANE;
full.ParCmd.PathChoice = PathChoice::COUNTERCLOCKWISE;
client.execute(full, 60.0);
```

## See also

{{fb MC_MoveCircularRelativeFB}} · {{fb MC_MoveCircularCamFB}} · {{fb MC_MoveLinearAbsoluteFB}}
