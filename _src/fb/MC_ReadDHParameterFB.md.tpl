## How it works

Reads the **kinematic model** of the robot: the Denavit-Hartenberg parameters `Alpha` [°], `A` [mm],
`D` [mm], `Theta` [°] of every joint, the direction of each joint (`PositiveJointDirection`) and the
zero positions (`JointZeroPosition`), all in `OutCmd.DHParameter` (index 0 = joint 1).

- `ModifiedConvention` tells how to read the values: classic (FALSE) or modified DH convention.
- Values the robot does not provide are 0.
- Use it to calculate kinematics on the PLC, or to check a robot model.

<!-- parameters -->

## Examples

<!-- st Dh -->
<!-- done -->
Model := Dh.OutCmd.DHParameter;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadDHParameterFB

dh = client.execute(MC_ReadDHParameterFB()).OutCmd.DHParameter
for j in range(6):
    print(f"J{j + 1}: a={dh.A[j]} d={dh.D[j]} alpha={dh.Alpha[j]}")
```

## See also

{{fb MC_CalculateForwardKinematicFB}} · {{fb MC_ReadRobotDataFB}}
