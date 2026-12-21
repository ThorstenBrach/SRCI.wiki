## How it works

Reads the **kinematic model** of the robot arm as Denavit-Hartenberg (DH) parameters. The robot
does not move. The result is in `OutCmd.DHParameter` ({{type DHParameter}}): one entry per joint
(index 0 = joint 1, up to 7 joints) with

- `Theta` [°] – rotation about the axis of the previous joint; for a rotating joint the joint
  angle adds to it when the robot moves,
- `D` [mm] – offset along the axis of the previous joint,
- `A` [mm] – length of the common normal between the two joint axes,
- `Alpha` [°] – twist between the two joint axes,
- `PositiveJointDirection` – the sense of rotation in which the joint value counts up (TRUE = to
  the right, as defined by the specification),
- `JointZeroPosition` – offset between the zero position of the robot and the zero position of the
  model.

{{figure rd_dh_parameters}}

**When to use it.** Calculate kinematics on the PLC (e.g. a forward transformation for a
visualization or a plausibility check of positions), build a 3D model of the cell, or compare the
robot with the expected type. To let the robot calculate a pose use
{{fb MC_CalculateForwardKinematicFB}} / {{fb MC_CalculateInverseKinematicFB}}.

**Convention.** `ParCmd.ModifiedConvention` chooses the form of the answer: FALSE (default) the
classic DH convention, TRUE the modified convention (the parameters are assigned to the links in a
different order, so the numbers differ). Use the convention your kinematics code expects.

- Values the robot does not provide are 0 – a row of zeros is no proof of a joint without length.
- Lengths are in [mm], angles in [°]; convert before using trigonometric functions.
- The block has no `ProcessingMode`; it runs at once, next to the motions.

<!-- parameters -->

## Examples

<!-- st Dh -->
Dh.ParCmd.ModifiedConvention := FALSE;   // classic convention
<!-- done -->
Model := Dh.OutCmd.DHParameter;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadDHParameterFB

dh = client.execute(MC_ReadDHParameterFB()).OutCmd.DHParameter
for j in range(6):
    print(f"J{j + 1}: a={dh.A[j]} d={dh.D[j]} alpha={dh.Alpha[j]} theta={dh.Theta[j]}")
```

### C++

```cpp
MC_ReadDHParameterFB read;
const auto& dh = client.execute(read).OutCmd.DHParameter;
for (int j = 0; j < 6; ++j) {
    std::printf("J%d: a=%.2f d=%.2f alpha=%.2f theta=%.2f\n", j + 1, dh.A[j], dh.D[j], dh.Alpha[j], dh.Theta[j]);
}
```

## See also

{{fb MC_CalculateForwardKinematicFB}} · {{fb MC_CalculateInverseKinematicFB}} · {{fb MC_ReadRobotDataFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
