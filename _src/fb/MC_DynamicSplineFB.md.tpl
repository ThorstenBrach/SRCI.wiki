## How it works

DynamicSpline creates a spline and **moves along it at the same time**: while `Enable` is TRUE the
points are sent to the robot controller, and the robot starts as soon as enough points are there –
further points can be added while it already moves. Nothing is stored for later; for a path that
is run again and again use {{fb MC_CreateSplineFB}} and {{fb MC_MoveSplineFB}}.

{{figure bm_dynamic_spline}}

**When to use it:** for paths that are calculated during the process – from a camera or a
measurement of the part, or from a contour that is streamed in pieces.

**Important parameters:**

- `StartPosition`: the motion starts when this many points are on the robot controller. A larger
  value means more points known in advance, a smaller value an earlier start.
- `Mode`: how the path is calculated from the points – *DISCRETE_POINTS*, *BEZIER_SPLINE*,
  *B_SPLINES*, *CUBIC_HERMITE_SPLINE* or *C_SPLINES*; robot controllers support only some of them.
- `SplineData[1..64]`: per point the `Position` in frame `FrameNo` for tool `ToolNo`, dynamics rates
  and `MoveTime`. **Set the rates of every point** (negative = default of the robot) – the start
  value 0 means the internal minimum speed. Two equal points with a `MoveTime` give a dwell time.
- `BlendingMode` / `BlendingParameter` decide the transition to the next motion at the end, as for
  every motion block. The start value of `BlendingParameter` is [10, 0], as in
  the Move blocks; set it when you use a blending mode.

**Behavior over time:**

- Rising edge of `Enable`: the block checks the parameters and starts sending the points one after
  the other. `Enabled` is TRUE while the command is buffered or active.
- Fill further entries of `SplineData` while the block is enabled; changes are sent and confirmed
  with `ParameterAccepted`.
- `OutCmd.Buffered` (points on the robot controller), `Calculated` (segments that can no longer
  change), `ActiveIndex`, `SegmentProgress` and `RemainingDistance` show the progress;
  `TrajectoryCompleted` is TRUE when the robot has finished the path.
- `Enable` FALSE before the end aborts the motion – keep it TRUE until `TrajectoryCompleted`.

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
    p = dyn.ParCmd.SplineData[i]
    p.Position = pos
    p.VelocityRate = p.AccelerationRate = p.DecelerationRate = p.JerkRate = -1.0
client.enable(dyn)
client.run_until(lambda: dyn.OutCmd.TrajectoryCompleted, timeout=120.0)
client.disable(dyn)
```

### C++

```cpp
auto& dyn = client.create<MC_DynamicSplineFB>();
dyn.ParCmd.StartPosition = 3;
int i = 1;
for (const RobotCartesianPosition& pos : first_points) {
    auto& p = dyn.ParCmd.SplineData[i++];
    p.Position = pos;
    p.VelocityRate = p.AccelerationRate = p.DecelerationRate = p.JerkRate = -1.0F;
}
client.enable(dyn);
client.run_until([&] { return dyn.OutCmd.TrajectoryCompleted; }, 120.0);
client.disable(dyn);
```

## See also

{{fb MC_CreateSplineFB}} · {{fb MC_MoveSplineFB}}
