## How it works

Lets the robot controller calculate the **Cartesian position that belongs to a joint position**
(forward kinematics). You give the joint angles in `ParCmd.JointPosition`; the block returns where
the TCP of tool `ToolNo` would be, seen in frame `FrameNo`, in `OutCmd.CartesianPosition`. The robot
does not move.

{{figure fa_kinematics}}

The first part of the animation is this block: one set of joint angles gives exactly one TCP
position. The other parts show the opposite direction, {{fb MC_CalculateInverseKinematicFB}}.

Typical tasks:

- Turn positions that were taught as joint values into Cartesian targets, e.g. for a linear motion
  ({{fb MC_MoveLinearAbsoluteFB}}) or to add an offset in X, Y, Z.
- Show on an HMI where a stored joint position is in the cell.
- Check a joint position against a work area before the robot goes there.

The opposite direction is {{fb MC_CalculateInverseKinematicFB}}; to change only the frame of a
Cartesian position use {{fb MC_CalculateCartesianPositionFB}}. For the *current* position of the robot
read it with {{fb MC_ReadActualPositionFB}} instead.

Behaviour: an Execute block outside the sequence; it runs in parallel to the motions and ends with
`Done` when the result is there (see [Function block behavior](Concepts-FunctionBlockBehavior)).

Points to watch:

- The result contains the **arm configuration and the turn numbers** of the joint position. Keep
  them when you use the position as a target – they make sure the robot reaches it in the same
  posture.
- `OutCmd.TargetToolNoReturn` / `TargetFrameNoReturn` repeat the tool and frame of the result.
- `ToolNo` and `FrameNo` must exist on the robot controller (`ERR_TOOLNO_UNAVAILABLE`,
  `ERR_FRAMENO_UNAVAILABLE`). The calculation uses the tool and frame data stored there.
- External axes in the joint position are used as the robot controller defines them; check the
  robot documentation.

<!-- parameters -->

## Examples

<!-- st Fk -->
Fk.ParCmd.JointPosition := Joints;
Fk.ParCmd.ToolNo := 1;
Fk.ParCmd.FrameNo := 0;
<!-- done -->
Tcp := Fk.OutCmd.CartesianPosition;
<!-- /st -->

### Python

```python
from srci.fb import MC_CalculateForwardKinematicFB

fk = MC_CalculateForwardKinematicFB()
fk.ParCmd.JointPosition = joints
fk.ParCmd.ToolNo = 1
tcp = client.execute(fk).OutCmd.CartesianPosition
```

### C++

```cpp
MC_CalculateForwardKinematicFB fk;
fk.ParCmd.JointPosition = joints;
fk.ParCmd.ToolNo = 1;
const auto tcp = client.execute(fk).OutCmd.CartesianPosition;
```

## See also

{{fb MC_CalculateInverseKinematicFB}} · {{fb MC_CalculateCartesianPositionFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
