## How it works

Lets the robot controller calculate the **joint position for a Cartesian position** (inverse
kinematics). You give the TCP position `ParCmd.CartesianPosition` of tool `ToolNo` in frame
`FrameNo`; the block returns the joint angles in `OutCmd.JointPosition`. The robot does not move.

A six-axis robot can usually reach the same TCP pose in several postures. The **arm configuration**
(`CartesianPosition.Config`: shoulder, elbow, wrist) and the **turn numbers**
(`CartesianPosition.TurnNumber`) choose the solution. With `USE_CONFIG` the values in the position
are used; with `FREE` the robot controller may choose a posture itself.

{{figure fa_kinematics}}

The animation shows the three cases: forward (the opposite block), one target with two postures,
and a target out of reach, where the block ends with `Error`.

Typical tasks:

- **Reachability check** before a motion: if the position cannot be reached (outside the work space,
  or not in the requested posture), the block ends with `Error` instead of `Done` – no motion is
  started and nothing has to be recovered.
- Prepare a joint target for {{fb MC_MoveAxesAbsoluteFB}}, e.g. to reach a Cartesian position with
  a defined posture.
- Check joint limits of a planned position on the PLC side.

The opposite direction is {{fb MC_CalculateForwardKinematicFB}}.

Behaviour: an Execute block outside the sequence; it runs in parallel to the motions and ends with
`Done` or `Error` (see [Function block behavior](Concepts-FunctionBlockBehavior)). For a check, take
the result with `Error` as an answer, not as a fault of the program: in Python use
`execute(..., check=False)`, in C++ `execute(ik, 30.0, false)`.

Points to watch:

- `ToolNo` and `FrameNo` must exist on the robot controller; the calculation uses the tool and frame
  data stored there.
- Invalid configuration values are refused by the library (`ERR_CONFIGMODE_SHOULDER_INVALID`,
  `…_ELBOW_INVALID`, `…_WRIST_INVALID`).
- A valid result says nothing about collisions with the cell.

<!-- parameters -->

## Examples

<!-- st Ik -->
Ik.ParCmd.CartesianPosition := Target;
Ik.ParCmd.ToolNo := 1;
Ik.ParCmd.FrameNo := 1;
<!-- done -->
Joints := Ik.OutCmd.JointPosition;
<!-- /st -->

### Python

```python
from srci.fb import MC_CalculateInverseKinematicFB

ik = MC_CalculateInverseKinematicFB()
ik.ParCmd.CartesianPosition = target
ik.ParCmd.ToolNo, ik.ParCmd.FrameNo = 1, 1
result = client.execute(ik, check=False)
reachable = not result.Error
```

### C++

```cpp
MC_CalculateInverseKinematicFB ik;
ik.ParCmd.CartesianPosition = target;
ik.ParCmd.ToolNo = 1;
ik.ParCmd.FrameNo = 1;
client.execute(ik, 30.0, false);        // check = false: no exception on Error
const bool reachable = !ik.Error;
```

## See also

{{fb MC_CalculateForwardKinematicFB}} · {{fb MC_MoveAxesAbsoluteFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
