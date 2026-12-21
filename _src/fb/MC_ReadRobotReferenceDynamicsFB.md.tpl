## How it works

Reads the **reference dynamics** of the robot: the values that 100 % of a rate stands for. Motion
blocks give their speed as `VelocityRate`, `AccelerationRate`, … in %; these values turn the
percentages into physical units.

The result is in `OutCmd.DynamicValues` ({{type ReferenceDynamics}}):

- `VelocityReference` – path velocity [mm/s] at 100 %,
- `AccelerationReference` / `DecelerationReference` – path acceleration / deceleration [mm/s²],
- `JerkReference` – jerk [mm/s³],
- `Timestamp` of the data.

`-1` means the robot gives no value (deceleration and jerk are optional). The references apply to
Cartesian path motions; for joint motions the robot uses the maximum of each axis.

**Example.** With `VelocityReference` = 1000 mm/s a linear motion with `VelocityRate` = 25 % runs
at 250 mm/s (before the speed override).

The figure shows the whole chain from the rate of a motion block to the speed of the robot, which
block sets which step, and what the values -1 (do not change) and 0 (minimal value) do in the
write blocks:

{{figure fc_dynamics_chain}}

**PLC copy.** With `UpdateSystemData = TRUE` (default) a successful read also stores the values in
the PLC copy (`ReferenceDynamics` of the {{fb MC_RobotTaskFB}}, in Python
`client.program.reference_dynamics`, in C++ `client.program().reference_dynamics`). The RobotTask reads them by itself during the
synchronization (if configured, see
[RobotTask and initialization](Concepts-RobotTask#synchronization-of-data)).

**When to use it.** Convert a speed in mm/s from a recipe into a rate, show the real speed on an
HMI, or check the values before changing them with {{fb MC_WriteRobotReferenceDynamicsFB}}. The
rates used when a block passes `-1` are read with {{fb MC_ReadRobotDefaultDynamicsFB}}. The block
has no `ProcessingMode`; it runs at once, next to the motions.

<!-- parameters -->

## Examples

<!-- st ReadRef -->
<!-- done -->
Velocity100Percent := ReadRef.OutCmd.DynamicValues.VelocityReference;  // mm/s at 100 %
// MoveLin : MC_MoveLinearAbsoluteFB, RecipeSpeed in mm/s
MoveLin.ParCmd.VelocityRate := 100.0 * RecipeSpeed / Velocity100Percent;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadRobotReferenceDynamicsFB

d = client.execute(MC_ReadRobotReferenceDynamicsFB()).OutCmd.DynamicValues
print(f"100 % = {d.VelocityReference} mm/s")
rate = 100.0 * 250.0 / d.VelocityReference      # rate [%] for 250 mm/s
```

### C++

```cpp
MC_ReadRobotReferenceDynamicsFB read;
const auto& d = client.execute(read).OutCmd.DynamicValues;
std::printf("100 %% = %.1f mm/s\n", d.VelocityReference);
const REAL rate = 100.0F * 250.0F / d.VelocityReference;    // rate [%] for 250 mm/s
```

## See also

{{fb MC_WriteRobotReferenceDynamicsFB}} · {{fb MC_ReadRobotDefaultDynamicsFB}} · [Motion parameters](Concepts-MotionParameters#dynamics-rates-in-percent)
