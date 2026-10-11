## How it works

Reads the **force and torque at the TCP** measured by the sensor of the robot (`OutCmd.ActualForce`:
X, Y, Z [N], Rx, Ry, Rz [Nm]) in tool or frame (`ReferenceType`, `ToolNo`, `FrameNo`).

- `ProcessingMode` `CONTINUOUS`: new values whenever they change, until `DEACTIVATE`. Also as trigger
  action.
- The sensor must be configured on the robot controller.

<!-- parameters -->

## Examples

<!-- st ReadF -->
ReadF.ParCmd.ToolNo := 1;
<!-- done -->
Fz := ReadF.OutCmd.ActualForce[2];
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadActualForceFB

f = client.execute(MC_ReadActualForceFB()).OutCmd.ActualForce
print(f"Fz = {f[2]:.1f} N")
```

## See also

{{fb MC_ForceControlFB}}
