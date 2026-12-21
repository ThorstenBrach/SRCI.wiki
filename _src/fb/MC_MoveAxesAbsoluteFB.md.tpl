## How it works

MoveAxesAbsolute moves **all joints to given angles** (`ParCmd.JointPosition`: J1..J6 and the
external axes E1..E6). The joints start and stop together; the path of the TCP in space is a curve
that follows from the joint motion, not a straight line.

{{figure linear_vs_joint}}

**When to use it:** joint positions are unambiguous – no tool, frame, arm configuration or turn
number is needed to describe the target. That makes this block the safe choice for a home or
parking position, for leaving an awkward pose near a singularity, and for positions taught on the
robot as joint values. Use {{fb MC_MoveDirectAbsoluteFB}} for a Cartesian target reached the same
fast way, {{fb MC_MoveLinearAbsoluteFB}} when the path in space matters, and
{{fb MC_MoveAxesRelativeFB}} to move joints by a difference.

**Important parameters:**

- `JointPosition`: degrees for rotary axes, mm for linear axes (see
  `AxesGroup.State.RobotData.AxisJointUnit`). Start from the actual joint position
  ({{fb MC_ReadActualPositionFB}}) and change the joints you need, as in the Python and C++ examples.
- Speed: `VelocityRate`, `AccelerationRate`, `DecelerationRate`, `JerkRate` in % of the reference
  values of the robot; a negative value (default) takes the default of the robot controller. Or a
  fixed duration with `MoveTime` (> 0; the rates are then not used). The speed override scales
  the result. See [Motion parameters](Concepts-MotionParameters).
- `BlendingMode` / `BlendingParameter`: stop exactly at the target or blend into the next buffered
  motion; `AbortingMode` / `SequenceFlag`: append to the buffer or replace the running motion. See
  [Function block behavior](Concepts-FunctionBlockBehavior#several-motions-in-a-row-the-buffer).
- `Manipulation` = TRUE allows {{fb MC_MoveSuperImposedFB}} to add an offset to this motion;
  `EmitterID` starts or stops trigger actions while it runs ([Triggers](Concepts-Triggers)).
- `OutCmd.Progress` [%] shows how far the motion has come (-1 if the robot controller does not
  report it).

**Behavior over time:** like every motion block – `CommandBuffered` while waiting in the buffer,
`Active` while moving, `Done` at the target. A new rising edge of `Execute` while the block is
still `Busy` is ignored, a changed target is not used (this is intended: every command gets exactly one answer). Wait for the end or use
a second instance.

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

### C++

```cpp
MC_ReadActualPositionFB read;
RobotJointPosition home = client.execute(read).OutCmd.ActualJointPosition;  // keeps the external axes
home.J1 = 0.0F;
home.J2 = 30.0F;
home.J3 = 60.0F;
home.J4 = 0.0F;
home.J5 = 90.0F;
home.J6 = 0.0F;

MC_MoveAxesAbsoluteFB move;
move.ParCmd.JointPosition = home;
move.ParCmd.VelocityRate = 20.0F;
client.execute(move, 60.0);
```

## See also

{{fb MC_MoveDirectAbsoluteFB}} · {{fb MC_MoveLinearAbsoluteFB}} · {{fb MC_MoveAxesRelativeFB}}
