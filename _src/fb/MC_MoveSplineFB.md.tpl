## How it works

Runs the spline `SplineID` stored with {{fb MC_CreateSplineFB}} as **one motion** from the current
position; every point is passed exactly.

- `BlendingMode` / `BlendingParameter` and `MoveTime` as for every motion block
  ([Motion parameters](Concepts-MotionParameters)).
- `OutCmd.Progress` and `RemainingDistance` show how far the motion has come.
- An unknown `SplineID` gives an error of the robot.

<!-- parameters -->

## Examples

<!-- st RunSpline -->
RunSpline.ParCmd.SplineID := 1;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveSplineFB

run = MC_MoveSplineFB()
run.ParCmd.SplineID = 1
client.execute(run, timeout=120.0)
```

## See also

{{fb MC_CreateSplineFB}} · {{fb MC_DynamicSplineFB}}
