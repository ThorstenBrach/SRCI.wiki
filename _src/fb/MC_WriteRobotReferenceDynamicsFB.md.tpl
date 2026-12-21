## How it works

Writes the **reference dynamics** of the robot: the absolute values that 100 % of a rate stands for –
path velocity [mm/s], acceleration and deceleration [mm/s²] and jerk [mm/s³]. All rates of the
motion blocks and of the default dynamics are percentages of these values.

Changing them changes the meaning of every rate: with a reference velocity of 500 mm/s a
`VelocityRate` of 50 % is 250 mm/s. Use it to adapt a whole program to a slower or faster process
(for example a more sensitive part) without touching every motion. To change only the motions that
use the default rates, use {{fb MC_WriteRobotDefaultDynamicsFB}}; to scale all motions for a while,
use the speed override ({{fb MC_ChangeSpeedOverrideFB}}).

The figure shows the whole chain from the rate of a motion block to the speed of the robot, which
block sets which step, and what the values -1 (do not change) and 0 (minimal value) do in the
write blocks:

{{figure fc_dynamics_chain}}

**The values in `ParCmd.DynamicValues`:**

| Value | Effect |
|---|---|
| `< 0` | this value is not changed |
| `≥ 0` | new reference value in [mm/s], [mm/s²] or [mm/s³] |

> [!TIP]
> The start values of `DynamicValues` are -1.0 (do not change). A block written with only
> `VelocityReference` set therefore changes only the reference velocity; acceleration,
> deceleration and jerk keep their values. (Up to library 1.5.5.0 the start values were 0.0.)

- `OutCmd.ReferenceDynamicValues` returns the reference values that are active after the command.
- Deceleration and jerk are not used by every robot; the robot may ignore or refuse them. The robot
  refuses values it cannot use; check the robot documentation for its limits.
- A running motion keeps its dynamics; the new values apply from the next motion on.
- If the reference dynamics are synchronized by the {{fb MC_RobotTaskFB}} (`ReferenceDynamics`),
  keep the PLC copy in step or write through the synchronization, see
  [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data).

<!-- parameters -->

## Examples

<!-- st WriteRef -->
WriteRef.ParCmd.DynamicValues.VelocityReference     := 500.0;   // mm/s at 100 %
WriteRef.ParCmd.DynamicValues.AccelerationReference := 2000.0;  // mm/s²
WriteRef.ParCmd.DynamicValues.DecelerationReference := -1.0;    // unchanged
WriteRef.ParCmd.DynamicValues.JerkReference         := -1.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_WriteRobotReferenceDynamicsFB

block = MC_WriteRobotReferenceDynamicsFB()
d = block.ParCmd.DynamicValues
d.VelocityReference = 500.0        # mm/s at 100 %
d.AccelerationReference = 2000.0   # mm/s²
d.DecelerationReference = -1.0     # not changed
d.JerkReference = -1.0
client.execute(block)
print(block.OutCmd.ReferenceDynamicValues)
```

### C++

```cpp
MC_WriteRobotReferenceDynamicsFB block;
auto& d = block.ParCmd.DynamicValues;
d.VelocityReference = 500.0F;        // mm/s at 100 %
d.AccelerationReference = 2000.0F;   // mm/s^2
d.DecelerationReference = -1.0F;     // not changed
d.JerkReference = -1.0F;
client.execute(block);
std::printf("%.1f mm/s\n", block.OutCmd.ReferenceDynamicValues.VelocityReference);
```

## See also

{{fb MC_ReadRobotReferenceDynamicsFB}} · {{fb MC_WriteRobotDefaultDynamicsFB}} ·
[Motion parameters](Concepts-MotionParameters#dynamics-rates-in-percent)
