## How it works

Moves the TCP on a **straight line** to a target that is given as **joint position**
(`ParCmd.JointPosition`). The robot calculates the Cartesian target from the joint angles and the
tool `ToolNo` and then moves linearly.

- Advantage over {{fb MC_MoveLinearAbsoluteFB}}: the target pose is unambiguous (no configuration
  or turn numbers needed), e.g. for positions taught as joint angles.
- `OriMode` chooses how the orientation changes on the way (linear, joint interpolated, fixed,
  along the path).
- Speed and blending as for every motion block, see [Motion parameters](Concepts-MotionParameters).

<!-- parameters -->

## Examples

<!-- st MoveJ -->
MoveJ.ParCmd.JointPosition    := TaughtJoints;    // joint values, the path is a straight line
MoveJ.ParCmd.JointPosition.J1 := TaughtJoints.J1 + 10.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveLinearAbsoluteJFB, MC_ReadActualPositionFB
import copy

target = copy.deepcopy(client.execute(MC_ReadActualPositionFB()).OutCmd.ActualJointPosition)
target.J1 += 10.0

move = MC_MoveLinearAbsoluteJFB()
move.ParCmd.JointPosition = target
client.execute(move, timeout=30.0)
```

## See also

{{fb MC_MoveLinearAbsoluteFB}} · {{fb MC_MoveAxesAbsoluteFB}}
