## How it works

Reads the software limits of the joints: for J1 … J6 and the external axes E1 … E6 the lowest and
highest position [° or mm] the robot controller allows. Motions beyond them are refused by the
robot.

- The result is in `OutCmd.LimitValues`; `OutCmd.DataChanged` tells whether the limits were changed
  on the robot since they were last read.
- With `UpdateSystemData = TRUE` (default) they are also stored in the PLC copy (`SWLimits` of the
  {{fb MC_RobotTaskFB}}, in Python `client.program.sw_limits`).
- Use them e.g. to check a target before sending it, or to scale a jog slider in an HMI.

Writing the limits (`MC_WriteRobotSWLimitsFB`) belongs to the Optional profile.

<!-- parameters -->

## Examples

<!-- st ReadLimits -->
<!-- done -->
J1Min := ReadLimits.OutCmd.LimitValues.J1LowerLimit;
J1Max := ReadLimits.OutCmd.LimitValues.J1UpperLimit;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadRobotSWLimitsFB

lim = client.execute(MC_ReadRobotSWLimitsFB()).OutCmd.LimitValues
print(f"J1: {lim.J1LowerLimit} … {lim.J1UpperLimit} °")
```

## See also

{{fb MC_MoveAxesAbsoluteFB}} · [Profiles](Concepts-Profiles)
