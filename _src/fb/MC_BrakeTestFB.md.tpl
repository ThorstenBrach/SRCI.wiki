## How it works

Runs the **brake test** of the robot for the selected axes (`RobotAxesActive` J1 … J6,
`ExternalAxesActive` E1 … E6 – select them, none is selected by default).

- The robot moves during the test and ends where it started.
- Result when `Done`: `OutCmd.RobotAxesStatus` / `ExternalAxesStatus` (TRUE = passed) and warnings per
  axis. If a brake fails, the robot stops with a warning – move it to a safe position.
- Many robots require the test cyclically (`BrakeTestRequired` in the status / user data) and stop
  when the time is over.
- An interrupted test is invalid and must be repeated.

<!-- parameters -->

## Examples

<!-- st Brake -->
Brake.ParCmd.RobotAxesActive.AxisJ1 := TRUE;
Brake.ParCmd.RobotAxesActive.AxisJ2 := TRUE;
Brake.ParCmd.RobotAxesActive.AxisJ3 := TRUE;
<!-- done -->
BrakesOk := Brake.OutCmd.RobotAxesStatus.AxisJ1 AND Brake.OutCmd.RobotAxesStatus.AxisJ2 AND Brake.OutCmd.RobotAxesStatus.AxisJ3;
<!-- /st -->

### Python

```python
from srci.fb import MC_BrakeTestFB

test = MC_BrakeTestFB()
for j in ("AxisJ1", "AxisJ2", "AxisJ3", "AxisJ4", "AxisJ5", "AxisJ6"):
    setattr(test.ParCmd.RobotAxesActive, j, True)
st = client.execute(test, timeout=300.0).OutCmd.RobotAxesStatus
print("passed" if all(getattr(st, f"AxisJ{i}") for i in range(1, 7)) else "brake failed")
```

## See also

{{fb MC_OpenBrakeFB}} · [User data](Concepts-UserData)
