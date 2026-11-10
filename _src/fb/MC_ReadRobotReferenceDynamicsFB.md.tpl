## How it works

Reads the **reference dynamics**: the values that 100 % of a rate stands for – path velocity [mm/s],
acceleration and deceleration [mm/s²] and jerk [mm/s³]. `-1` means the robot has no such limit
(deceleration and jerk are optional).

The result is in `OutCmd.DynamicValues`. With `UpdateSystemData = TRUE` (default) it is also
stored in the PLC copy (`ReferenceDynamics` of the {{fb MC_RobotTaskFB}}, in Python
`client.program.reference_dynamics`).

<!-- parameters -->

## Examples

<!-- st ReadRef -->
<!-- done -->
Velocity100Percent := ReadRef.OutCmd.DynamicValues.VelocityReference;  // mm/s at 100 %
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadRobotReferenceDynamicsFB

d = client.execute(MC_ReadRobotReferenceDynamicsFB()).OutCmd.DynamicValues
print(f"100 % = {d.VelocityReference} mm/s")
```

## See also

{{fb MC_WriteRobotReferenceDynamicsFB}} · [Motion parameters](Concepts-MotionParameters#dynamics-rates-in-percent)
