## How it works

Lets the robot controller calculate the **Cartesian position** that belongs to a joint position
(`ParCmd.JointPosition`), for the tool `ToolNo` in the frame `FrameNo`.

- Result: `OutCmd.CartesianPosition` including configuration and turn numbers;
  `TargetToolNoReturn` / `TargetFrameNoReturn` repeat tool and frame.
- A pure calculation on the robot controller; the robot does not move. It runs in parallel to the
  motions.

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

## See also

{{fb MC_CalculateInverseKinematicFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
