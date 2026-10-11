## How it works

Creates a spline and **moves along it at the same time**, while `Enable` is TRUE: points are sent while
the robot is already moving, e.g. for paths calculated during the process.

- `Mode`: how the points are connected – discrete points, Bezier, B-splines, cubic Hermite or
  C-splines (the robot supports some of them).
- `SplineData[1..64]`: per point the `Position`, dynamics rates (-1 = default), `ToolNo`, `FrameNo`
  and `MoveTime`; two equal points with a `MoveTime` give a dwell time. Set the rates of every point
  – the start value 0 means minimum speed.
- `StartPosition`: the motion starts when this many points are buffered. A point with all zeros ends
  the spline.
- `OutCmd`: `Buffered` (points on the robot), `Calculated` (segments that can no longer change),
  `ActiveIndex`, `SegmentProgress`, `RemainingDistance`, `TrajectoryCompleted`.
- `Enable` FALSE before the end aborts the motion.

<!-- parameters -->

## Examples

<!-- st DynSpline -->
DynSpline.ParCmd.Mode := SplineMode.C_SPLINES;
DynSpline.ParCmd.StartPosition := 3;
<!-- done -->
// add further points to DynSpline.ParCmd.SplineData while the robot moves
<!-- /st -->

### Python

```python
from srci.fb import MC_DynamicSplineFB

dyn = MC_DynamicSplineFB()
dyn.ParCmd.StartPosition = 3
for i, pos in enumerate(first_points, start=1):
    dyn.ParCmd.SplineData[i].Position = pos
client.enable(dyn)
client.run_until(lambda: dyn.OutCmd.TrajectoryCompleted, timeout=120.0)
client.disable(dyn)
```

## See also

{{fb MC_CreateSplineFB}} · {{fb MC_MoveSplineFB}}
