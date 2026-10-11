## How it works

Stores a **spline** (a smooth path through up to 64 points) on the robot controller under `SplineID`;
{{fb MC_MoveSplineFB}} runs it later, as often as needed, until {{fb MC_DeleteSplineFB}} removes it.

- `Mode`: how the points are connected – discrete points, Bezier, B-splines, cubic Hermite or
  C-splines (the robot supports some of them).
- `SplineData[1..64]`: per point the `Position`, dynamics rates (-1 = default), `ToolNo`, `FrameNo`
  and `MoveTime`; two equal points with a `MoveTime` give a dwell time. Set the rates of every point
  – the start value 0 means minimum speed.
- The points are transferred one after the other; `Done` comes after the last point. An existing
  `SplineID` gives an error – delete it first.

<!-- parameters -->

## Examples

<!-- st Spline -->
Spline.ParCmd.SplineID := 1;
Spline.ParCmd.Mode := SplineMode.C_SPLINES;
Spline.ParCmd.SplineData := Points;
<!-- /st -->

### Python

```python
from srci.fb import MC_CreateSplineFB
from srci.types import SplineMode

sp = MC_CreateSplineFB()
sp.ParCmd.SplineID, sp.ParCmd.Mode = 1, SplineMode.C_SPLINES
for i, pos in enumerate(points, start=1):
    p = sp.ParCmd.SplineData[i]
    p.Position = pos
    p.VelocityRate = p.AccelerationRate = p.DecelerationRate = p.JerkRate = -1.0
client.execute(sp, timeout=30.0)
```

## See also

{{fb MC_MoveSplineFB}} · {{fb MC_DynamicSplineFB}}
