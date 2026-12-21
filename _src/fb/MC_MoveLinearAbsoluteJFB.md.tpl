## How it works

Moves the TCP on a **straight line** to a target that is given as **joint position**
(`ParCmd.JointPosition`: J1 … J6, E1 … E6). The robot calculates the Cartesian pose of the target
from the joint values and the tool `ToolNo`, and then moves linearly to it. At the end the robot
stands exactly in the given joint position.

**When to use it:** the target was taught or read as joint values (e.g. with
{{fb MC_ReadActualPositionFB}}), but the way to it must be straight – e.g. moving into a machine
or along a fixture. Related blocks:

- {{fb MC_MoveLinearAbsoluteFB}}: the same path, target given as Cartesian position.
- {{fb MC_MoveAxesAbsoluteFB}}: the same joint target, reached joint-interpolated (curved path,
  faster, always possible).

{{figure linear_vs_joint}}

**Behavior over time:** like every buffered motion block, see
[Function block behavior](Concepts-FunctionBlockBehavior).

**Important parameters:**

- `JointPosition`: [°] for rotary joints, [mm] for linear joints. Because the target is a joint
  position, the arm configuration and the turn numbers are fixed by it – this block has no
  `FrameNo`, `ConfigMode` or `TurnMode`.
- `ToolNo`: the tool whose TCP moves on the straight line. Use the same tool as when the joint
  values were taught, otherwise the line is drawn by another point of the tool.
- `OriMode`: how the orientation changes on the way (`LINEAR_INTERPOLATED`, `JOINT_INTERPOLATED`,
  `FIX`, `PATH`).
- Speed, `MoveTime` and blending: see [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** a straight line is not always possible even if the target is reachable – if the line
passes a singular position or the start and target configuration differ, the robot refuses the
motion or stops with an error. Use {{fb MC_MoveAxesAbsoluteFB}} in that case.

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

### C++

```cpp
MC_ReadActualPositionFB read;
RobotJointPosition target = client.execute(read).OutCmd.ActualJointPosition;
target.J1 += 10.0F;

MC_MoveLinearAbsoluteJFB move;
move.ParCmd.JointPosition = target;
client.execute(move, 30.0);
```

## See also

{{fb MC_MoveLinearAbsoluteFB}} · {{fb MC_MoveAxesAbsoluteFB}} · {{fb MC_ReadActualPositionFB}}
