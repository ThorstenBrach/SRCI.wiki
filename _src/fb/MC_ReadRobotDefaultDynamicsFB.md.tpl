## How it works

Reads the **default dynamics** of the robot: the rates [%] it uses for a motion whose
`VelocityRate`, `AccelerationRate`, `DecelerationRate` or `JerkRate` is `-1` – and `-1` is the
start value of these rates in every motion block. So these values decide how fast a program runs
in which the rates were never set.

The figure shows the whole chain from the rate of a motion block to the speed of the robot, which
block sets which step, and what the values -1 (do not change) and 0 (minimal value) do in the
write blocks:

{{figure fc_dynamics_chain}}

The result is in `OutCmd.DynamicValues` ({{type DefaultDynamics}}): `VelocityRate`,
`AccelerationRate`, `DecelerationRate`, `JerkRate` in % of the reference dynamics, and the
`Timestamp` of the data. Deceleration and jerk are optional for the robot; if it does not provide
them, they are `-1`. What 100 % means in mm/s, mm/s², mm/s³ is read with
{{fb MC_ReadRobotReferenceDynamicsFB}}.

**PLC copy.** With `UpdateSystemData = TRUE` (default) a successful read also stores the values in
the PLC copy (`DefaultDynamics` of the {{fb MC_RobotTaskFB}}, in Python
`client.program.default_dynamics`, in C++ `client.program().default_dynamics`). The RobotTask reads them by itself during the synchronization
(if configured, see [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data)).

**When to use it.** Check the default speed before the first automatic run, show it on a service
screen, or read it, change it and write it back with {{fb MC_WriteRobotDefaultDynamicsFB}}. The
speed override ({{fb MC_ChangeSpeedOverrideFB}}) acts on top of these rates. The block has no
`ProcessingMode`; it runs at once, next to the motions.

<!-- parameters -->

## Examples

<!-- st ReadDefaults -->
<!-- done -->
DefaultVelocity := ReadDefaults.OutCmd.DynamicValues.VelocityRate;   // %
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadRobotDefaultDynamicsFB

d = client.execute(MC_ReadRobotDefaultDynamicsFB()).OutCmd.DynamicValues
print(f"default velocity {d.VelocityRate} %, acceleration {d.AccelerationRate} %")
```

### C++

```cpp
MC_ReadRobotDefaultDynamicsFB read;
const auto& d = client.execute(read).OutCmd.DynamicValues;
std::printf("default velocity %.1f %%, acceleration %.1f %%\n", d.VelocityRate, d.AccelerationRate);
```

## See also

{{fb MC_WriteRobotDefaultDynamicsFB}} · {{fb MC_ReadRobotReferenceDynamicsFB}} · [Motion parameters](Concepts-MotionParameters#dynamics-rates-in-percent)
