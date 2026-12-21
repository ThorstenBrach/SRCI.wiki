## How it works

Writes the **default dynamics** of the robot: the rates [%] of velocity, acceleration, deceleration
and jerk that the robot uses for every motion whose own `VelocityRate`, `AccelerationRate`, … are
negative (`-1`, "use the default"). The rates refer to the reference dynamics
({{fb MC_WriteRobotReferenceDynamicsFB}}): 100 % is the full reference value.

**When to use it:** to make all motions that use the defaults slower or faster in one step – for
example 30 % while a new program is tested, 100 % in production – without touching every motion
block. To scale *all* motions at once, including those with their own rates, use the speed
override instead ({{fb MC_ChangeSpeedOverrideFB}}).

The figure shows the whole chain from the rate of a motion block to the speed of the robot, which
block sets which step, and what the values -1 (do not change) and 0 (minimal value) do in the
write blocks:

{{figure fc_dynamics_chain}}

**The values in `ParCmd.DynamicValues`:**

| Value | Effect |
|---|---|
| `< 0` | this value is not changed |
| `0` | default rate 0 %: motions that use the default move with the robot's internal minimal value |
| `> 0` | new default rate [%], up to 655.35 |

> [!TIP]
> The start values of `DynamicValues` are -1.0 (do not change). A block written with only
> `VelocityRate` set therefore changes only the default velocity; acceleration, deceleration and
> jerk keep their values. Write 0 only on purpose: it sets the robot's internal minimal value.
> (Up to library 1.5.5.0 the start values were 0.0.)

- `OutCmd.DefaultDynamicValues` returns the defaults that are active after the command.
- A running motion keeps its dynamics; the new values apply from the next motion on.
- The block refuses values above 655.35 and non-numeric values (NaN). Values the robot cannot use
  are refused by the robot.
- If the default dynamics are synchronized by the {{fb MC_RobotTaskFB}} (`DefaultDynamics`), keep
  the PLC copy in step or write through the synchronization, see
  [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data).

<!-- parameters -->

## Examples

<!-- st WriteDefaults -->
WriteDefaults.ParCmd.DynamicValues.VelocityRate     := 30.0;  // % - all motions with VelocityRate -1
WriteDefaults.ParCmd.DynamicValues.AccelerationRate := -1.0;  // unchanged
WriteDefaults.ParCmd.DynamicValues.DecelerationRate := -1.0;
WriteDefaults.ParCmd.DynamicValues.JerkRate         := -1.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_WriteRobotDefaultDynamicsFB

block = MC_WriteRobotDefaultDynamicsFB()
d = block.ParCmd.DynamicValues
d.VelocityRate = 30.0       # % – all motions with VelocityRate = -1
d.AccelerationRate = -1.0   # unchanged
d.DecelerationRate = -1.0
d.JerkRate = -1.0
client.execute(block)
print(block.OutCmd.DefaultDynamicValues)
```

### C++

```cpp
MC_WriteRobotDefaultDynamicsFB block;
auto& d = block.ParCmd.DynamicValues;
d.VelocityRate = 30.0F;       // % - all motions with VelocityRate = -1
d.AccelerationRate = -1.0F;   // unchanged
d.DecelerationRate = -1.0F;
d.JerkRate = -1.0F;
client.execute(block);
std::printf("velocity %.1f %%\n", block.OutCmd.DefaultDynamicValues.VelocityRate);
```

## See also

{{fb MC_ReadRobotDefaultDynamicsFB}} · {{fb MC_WriteRobotReferenceDynamicsFB}} ·
[Motion parameters](Concepts-MotionParameters#dynamics-rates-in-percent)
