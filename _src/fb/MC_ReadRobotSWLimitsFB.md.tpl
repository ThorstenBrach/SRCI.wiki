## How it works

Reads the **software limits** of the axes: for the joints J1 … J6 and the external axes E1 … E6 the
lowest and highest position the robot controller allows (`J1LowerLimit`, `J1UpperLimit`, …), in
[°] for rotary and [mm] for linear axes. Motions beyond them are refused by the robot. The robot does not move.

- The result is in `OutCmd.LimitValues` ({{type SWLimits}}) with the `Timestamp` of the data.
  `OutCmd.DataChanged` tells whether the limits were changed on the robot since they were last
  read.
- Whether an axis is rotary or linear and whether it is used at all is in the robot data
  (`AxisJointUnit`, `AxisJointUsed`, … of {{fb MC_ReadRobotDataFB}}); limits of unused axes have no
  meaning.

The figure shows the limits of J1 in a top view, and why a written limit can apply only after a
restart:

{{figure fc_sw_limits}}

**PLC copy.** With `UpdateSystemData = TRUE` (default) a successful read also stores the values in
the PLC copy (`SWLimits` of the {{fb MC_RobotTaskFB}}, in Python `client.program.sw_limits`, in C++ `client.program().sw_limits`). The
RobotTask reads them by itself during the synchronization (if configured, see
[RobotTask and initialization](Concepts-RobotTask#synchronization-of-data)).

**When to use it.** Check a joint target before sending it with {{fb MC_MoveAxesAbsoluteFB}}, scale
a jog slider or a joint display on an HMI, or document the configuration of the robot. Changing
the limits with
{{fb MC_WriteRobotSWLimitsFB}} belongs to the Optional profile and is not offered by every robot.
The block has no `ProcessingMode`; it runs at once, next to the motions.

<!-- parameters -->

## Examples

<!-- st ReadLimits -->
<!-- done -->
J1Min := ReadLimits.OutCmd.LimitValues.J1LowerLimit;
J1Max := ReadLimits.OutCmd.LimitValues.J1UpperLimit;
TargetOk := (TargetJ1 >= J1Min) AND (TargetJ1 <= J1Max);
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadRobotSWLimitsFB

lim = client.execute(MC_ReadRobotSWLimitsFB()).OutCmd.LimitValues
print(f"J1: {lim.J1LowerLimit} … {lim.J1UpperLimit} °")
```

### C++

```cpp
MC_ReadRobotSWLimitsFB read;
const auto& lim = client.execute(read).OutCmd.LimitValues;
std::printf("J1: %.1f ... %.1f deg\n", lim.J1LowerLimit, lim.J1UpperLimit);
```

## See also

{{fb MC_WriteRobotSWLimitsFB}} · {{fb MC_MoveAxesAbsoluteFB}} · {{fb MC_ReadRobotDataFB}} · [Profiles](Concepts-Profiles)
