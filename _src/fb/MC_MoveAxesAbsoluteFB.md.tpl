## How it works

Moves all joints to the angles in `ParCmd.JointPosition` (J1..J6, external axes E1..E6). The
joints start and stop together; the path of the TCP in space is a curve that follows from the joint
motion.

- Joint positions are unambiguous: no tool, frame, configuration or turn number is needed to
  describe the target. That makes this block the safe choice for a home position or for leaving
  an awkward pose.
- Units: degrees for rotary axes, mm for linear axes (see `AxesGroup.State.RobotData.AxisJointUnit`).
- Speed: `VelocityRate` etc. in % of the reference values, `-1` = default of the robot; or a fixed
  duration with `MoveTime`.
- Buffering, blending and abort work as for every motion block, see
  [Function block behavior](Concepts-FunctionBlockBehavior) and [BlendingMode](Enumerations-BlendingMode).

{{figure linear_vs_joint}}

<!-- parameters -->

## Examples

<!-- st MoveHome -->
MoveHome.ParCmd.JointPosition := Home;    // e.g. J2 = 30, J3 = 60, J5 = 90
MoveHome.ParCmd.VelocityRate  := 20.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveAxesAbsoluteFB, MC_ReadActualPositionFB
import copy

home = copy.deepcopy(client.execute(MC_ReadActualPositionFB()).OutCmd.ActualJointPosition)
home.J1, home.J2, home.J3, home.J4, home.J5, home.J6 = 0.0, 30.0, 60.0, 0.0, 90.0, 0.0

move = MC_MoveAxesAbsoluteFB()
move.ParCmd.JointPosition = home
move.ParCmd.VelocityRate = 20.0
client.execute(move, timeout=60.0)
```

## See also

{{fb MC_MoveDirectAbsoluteFB}} · {{fb MC_MoveLinearAbsoluteFB}} · {{fb MC_MoveAxesRelativeFB}}
