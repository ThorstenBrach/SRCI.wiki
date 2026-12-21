## How it works

Reads the **force and torque at the TCP** measured by the force/torque sensor of the robot:
`OutCmd.ActualForce[0..2]` = force in X, Y, Z [N], `[3..5]` = torque around X, Y, Z [Nm]. The values
refer to the tool (`ReferenceType` `TOOL`, `ToolNo`) or to a frame (`FRAME`, `FrameNo`);
`CalibrationData` is the number of the load data used for the gravity compensation of the sensor.

{{figure fa_force_torque}}

The same force gives other numbers in the two references: in the axes of the tilted tool it splits
into X and Z, in the axes of the frame it is a pure Z force.

Use it to check a contact force, to log the force of a joining process, or to decide in the PLC
whether a part is present. To make the robot react to a force without the PLC delay use
{{fb MC_SetTriggerLimitFB}}; to limit or hold a force use {{fb MC_ForceLimitFB}} /
{{fb MC_ForceControlFB}}.

`ProcessingMode` decides how often it reads:

- `PARALLEL` (default): one value, then `Done`.
- `CONTINUOUS`: the values are updated until you send the block again with `DEACTIVATE`; `Valid` is
  TRUE while they are current.
- `TRIGGER_ONCE`, `TRIGGER_CONTINUOUS`, `TRIGGER_MULTIPLE` with `ListenerID` > 0: read at the moment
  a trigger fires – e.g. the force exactly at a point of the path. `OutCmd.InvocationCounter` counts
  the readings ([Triggers](Concepts-Triggers)).

The sensor must be configured on the robot controller. See
[Function block behavior](Concepts-FunctionBlockBehavior) for the outputs.

<!-- parameters -->

## Examples

<!-- st ReadF -->
ReadF.ParCmd.ToolNo := 1;
<!-- done -->
Fz := ReadF.OutCmd.ActualForce[2];
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadActualForceFB

f = client.execute(MC_ReadActualForceFB()).OutCmd.ActualForce
print(f"Fz = {f[2]:.1f} N")
```

### C++

```cpp
MC_ReadActualForceFB read;
const auto& f = client.execute(read).OutCmd.ActualForce;
std::printf("Fz = %.1f N\n", f[2]);
```

## See also

{{fb MC_ForceControlFB}} · {{fb MC_ForceLimitFB}} · {{fb MC_SetTriggerLimitFB}}
