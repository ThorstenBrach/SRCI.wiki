## How it works

Reads the **default dynamics**: the rates [%] the robot uses for a motion whose `VelocityRate`,
`AccelerationRate`, … are `-1`.

The result is in `OutCmd.DynamicValues`. With `UpdateSystemData = TRUE` (default) it is also
stored in the PLC copy (`DefaultDynamics` of the {{fb MC_RobotTaskFB}}, in Python
`client.program.default_dynamics`).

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
print(f"default velocity {d.VelocityRate} %")
```

## See also

{{fb MC_WriteRobotDefaultDynamicsFB}} · [Motion parameters](Concepts-MotionParameters#dynamics-rates-in-percent)
