## How it works

Lets the robot controller calculate the **joint position** for a Cartesian position
(`ParCmd.CartesianPosition` of tool `ToolNo` in frame `FrameNo`). The configuration and turn numbers
in the position choose the solution.

- Result: `OutCmd.JointPosition`. If the position cannot be reached, the robot answers with an error
  – a simple reachability check before a motion.
- A pure calculation on the robot controller; the robot does not move. It runs in parallel to the
  motions.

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

## See also

{{fb MC_CalculateForwardKinematicFB}} · {{fb MC_MoveAxesAbsoluteFB}}
