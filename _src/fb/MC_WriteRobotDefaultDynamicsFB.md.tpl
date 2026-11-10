## How it works

Writes the **default dynamics**: the rates [%] the robot uses for a motion whose `VelocityRate`,
`AccelerationRate`, … are `-1`.

This is a quick way to make all motions that use the defaults slower or faster. A value you do
not want to change is passed as a negative number.

- A running motion keeps its dynamics; the new values apply from the next motion on.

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
```

## See also

{{fb MC_ReadRobotDefaultDynamicsFB}} · [Motion parameters](Concepts-MotionParameters#dynamics-rates-in-percent)
