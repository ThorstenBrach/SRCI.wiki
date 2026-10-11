## How it works

**Releases the brakes** of selected axes while `Enable` is TRUE, so that they can be moved without
motor power (e.g. to free a trapped person or part after a collision).

> [!WARNING]
> With released brakes the arm can fall or move by its own weight. Support it before releasing.

- `RobotAxesBrakeRelease` (J1 … J6) and `ExternalAxesBrakeRelease` (E1 … E6) select the axes;
  `OutCmd.RobotAxesBrakeReleased` / `ExternalAxesBrakeReleased` show the real state.
- Only possible with drives off (robot not enabled) and a connected, synchronized interface.
- `Enable` FALSE closes the brakes again.

<!-- parameters -->

## Examples

<!-- st Brake -->
Brake.ParCmd.RobotAxesBrakeRelease.AxisJ3 := TRUE;
<!-- /st -->

### Python

```python
from srci.fb import MC_OpenBrakeFB

brake = MC_OpenBrakeFB()
brake.ParCmd.RobotAxesBrakeRelease.AxisJ3 = True
client.enable(brake)       # brake of J3 open
# ... move the axis by hand ...
client.disable(brake)      # brake closed
```

## See also

{{fb MC_BrakeTestFB}} · {{fb MC_EnableRobotFB}}
