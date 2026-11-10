## How it works

Writes the **reference dynamics**: the values that 100 % of a rate stands for – path velocity [mm/s],
acceleration and deceleration [mm/s²] and jerk [mm/s³]. `-1` means the robot has no such limit
(deceleration and jerk are optional).

Changing them changes the meaning of every rate: with a reference velocity of 500 mm/s a
`VelocityRate` of 50 % is 250 mm/s. Use it to adapt a program to a slower process without touching
every motion.

- A running motion keeps its dynamics; the new values apply from the next motion on.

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
```

## See also

{{fb MC_ReadRobotReferenceDynamicsFB}} · [Motion parameters](Concepts-MotionParameters#dynamics-rates-in-percent)
