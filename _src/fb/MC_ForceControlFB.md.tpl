## How it works

While `Enable` is TRUE, the robot **controls a force / torque at the TCP** (e.g. pressing, grinding,
inserting) by correcting the position of the running motion or of the standing robot. Needs a force
sensor and motions with `Manipulation` = TRUE.

- `TargetValue` [N / Nm] for X, Y, Z, Rx, Ry, Rz in tool or frame (`ReferenceType`). Every axis with a
  force must be set in `CompliantAxes`.
- Limits: `MaxVelocity` [%], `MaxDeviation` [mm / °] per axis (0 = none), `TargetWindow` [%] for the
  "reached" message.
- Sensor: on the robot controller (`ConnectionMode` `RC_SENSOR_ALGORITHM`) or values from the PLC
  (`SensorValue`, needs optional cyclic data). `SensorFrame`, `FixedSensor`, `CalibrationData`.
- On a problem: `ErrorReaction` (abort and move away by `ErrorVector`, abort, or no reaction).
- `OutCmd.ForceStatus`: applying force, specified force reached, maximum deviation reached, …
- Not possible together with an active force control, force limit, hard-stop search, soft switch,
  collision detection or free drive.

<!-- parameters -->

## Examples

<!-- st Force -->
Force.ParCmd.TargetValue[2] := 20.0;         // 20 N in Z of the tool
Force.ParCmd.CompliantAxes := 2#0000_0100;
<!-- done -->
Reached := Force.OutCmd.ForceStatus.SpecifiedForceTorqueReached;
<!-- /st -->

### Python

```python
from srci.fb import MC_ForceControlFB

force = MC_ForceControlFB()
force.ParCmd.TargetValue[2] = 20.0            # 20 N along Z of the tool
force.ParCmd.CompliantAxes = 0b000100
client.enable(force)
# ... motion with Manipulation = True ...
client.disable(force)
```

## See also

{{fb MC_ForceLimitFB}} · {{fb MC_ReadActualForceFB}}
