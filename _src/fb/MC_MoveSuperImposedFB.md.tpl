## How it works

**Adds an offset to a running motion** without interrupting it – e.g. a correction measured by a
sensor.

- The running motion must allow it (`Manipulation` = TRUE in the motion block).
- `Offset` (X, Y, Z, Rx, Ry, Rz) in the tool or frame (`ReferenceType`).
- `VelocityDiffRate`, `AccelerationDiffRate`, … are added to the dynamics of the running motion (within
  the limits of the robot); -1 = default.
- `ProcessingMode` `PARALLEL` (default): the offset applies to the current motion; `Done` when its
  shifted target is reached. `CONTINUOUS`: the offset stays over the following motions until
  `DEACTIVATE`. Also as trigger action.
- A new call replaces the active offset.

<!-- parameters -->

## Examples

<!-- st Shift -->
Shift.ParCmd.Offset.Y := 2.5;           // correction from a sensor
Shift.ParCmd.ReferenceType := ReferenceType.FRAME;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveSuperImposedFB

sup = MC_MoveSuperImposedFB()
sup.ParCmd.Offset.Y = 2.5
client.execute(sup, timeout=30.0)
```

## See also

{{fb MC_MoveSuperImposedDynamicFB}} · [Motion parameters](Concepts-MotionParameters)
