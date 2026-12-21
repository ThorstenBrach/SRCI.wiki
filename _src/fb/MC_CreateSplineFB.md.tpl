## How it works

CreateSpline **stores a spline** – a smooth path defined by up to 64 points – on the robot
controller under the number `SplineID`. The robot does not move. {{fb MC_MoveSplineFB}} runs the
stored spline later, as often as needed, until {{fb MC_DeleteSplineFB}} removes it.

{{figure bm_spline}}

**When to use it:** for paths that cannot be put together from lines and circles without stops or
visible corners – free-form contours for gluing, sealing, deburring or painting, or a smooth
transfer path around obstacles. If the points are only known while the robot moves, use
{{fb MC_DynamicSplineFB}}. For a few straight segments blended motions
({{fb MC_MoveLinearAbsoluteFB}} with `BlendingMode`) are often enough.

**Important parameters:**

- `Mode`: how the robot calculates the path from the points – *DISCRETE_POINTS*, *BEZIER_SPLINE*,
  *B_SPLINES*, *CUBIC_HERMITE_SPLINE* or *C_SPLINES*. Whether the path passes through every point
  or only near it depends on the mode. Robot controllers support only some of the modes; an
  unsupported one is answered with an error.
- `SplineData[1..64]`: per point the `Position` in frame `FrameNo` for tool `ToolNo`, the dynamics
  rates and `MoveTime`. Fill the points from index 1 without gaps; the library sends the points up
  to the highest entry that is not empty. Without any point the block ends with an error.
- Dynamics per point: `VelocityRate`, `AccelerationRate`, `DecelerationRate`, `JerkRate` in %,
  negative = default of the robot. **Set them for every point** – the start value 0 means the
  internal minimum speed. `MoveTime` > 0 gives a fixed time to reach the point instead; two equal
  points in a row with a `MoveTime` give a dwell time on the path.

**Behavior over time:** the points are sent one after the other, each confirmed by the robot
controller; `Done` comes after the last point. This takes a few cycles per point. An existing
`SplineID` gives an error – delete it first or use another number.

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

### C++

```cpp
MC_CreateSplineFB sp;
sp.ParCmd.SplineID = 1;
sp.ParCmd.Mode = SplineMode::C_SPLINES;
int i = 1;
for (const RobotCartesianPosition& pos : points) {
    auto& p = sp.ParCmd.SplineData[i++];
    p.Position = pos;
    p.VelocityRate = p.AccelerationRate = p.DecelerationRate = p.JerkRate = -1.0F;
}
client.execute(sp, 30.0);
```

## See also

{{fb MC_MoveSplineFB}} · {{fb MC_DeleteSplineFB}} · {{fb MC_DynamicSplineFB}}
