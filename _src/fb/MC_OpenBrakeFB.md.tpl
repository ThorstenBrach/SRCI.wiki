## How it works

**Releases the brakes** of selected axes while `Enable` is TRUE, so that they can be moved without
motor power – e.g. to free a trapped person or part after a collision, or to move an axis by hand
during service.

> [!WARNING]
> With released brakes the arm can fall or move by its own weight. Support it before releasing,
> and release one axis at a time.

- `RobotAxesBrakeRelease` (J1 … J6) and `ExternalAxesBrakeRelease` (E1 … E6) select the axes; no axis
  is selected at the start. `OutCmd.RobotAxesBrakeReleased` / `ExternalAxesBrakeReleased` show the
  real state reported by the robot – rely on these, not on your selection.
- Only possible with the drives off (robot not enabled, see {{fb MC_EnableRobotFB}}) and a connected,
  synchronized interface.
- The block works in the parallel buffer. While it is enabled, a changed selection is sent again
  (`ParameterAccepted`), so you can release and close single axes one after the other.
- `Enable` = FALSE closes all brakes of this block again. Check the `...BrakeReleased` outputs before
  you enable the robot again.

The figure shows the release of one brake: the selection, the state reported by the robot, and why
the arm must be supported.

{{figure fbb_open_brake}}

{{fb MC_BrakeTestFB}} is the opposite case: it checks that the brakes hold.

<!-- parameters -->

## Examples

<!-- st Brake -->
Brake.ParCmd.RobotAxesBrakeRelease.AxisJ3 := TRUE;
<!-- done -->
J3Free := Brake.OutCmd.RobotAxesBrakeReleased.AxisJ3;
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

### C++

```cpp
auto& brake = client.create<MC_OpenBrakeFB>();
brake.ParCmd.RobotAxesBrakeRelease.AxisJ3 = true;
client.enable(brake);      // brake of J3 open
// ... move the axis by hand ...
client.disable(brake);     // brake closed
```

## See also

{{fb MC_BrakeTestFB}} · {{fb MC_EnableRobotFB}} · [Operation modes](Concepts-OperationModes)
