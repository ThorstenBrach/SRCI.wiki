## How it works

Moves the **joints by a distance** (`ParCmd.JointDistance`: J1 … J6, E1 … E6) from the start of
the motion. The values are [°] for rotary joints and [mm] for linear joints. All joints start and
stop together (joint interpolation), so the TCP path in space is a curve.

**When to use it:** when the motion is defined in joint values and not by a point – turn the last
joint by 90° to turn a part or unscrew a cap, move an external axis (E1 …) by a fixed step, or
rotate the base away from a collision area without knowing the absolute angles. Related blocks:

- {{fb MC_MoveAxesAbsoluteFB}}: joint target as absolute values.
- {{fb MC_MoveDirectRelativeFB}}: distance in Cartesian values, point-to-point.
- {{fb MC_GroupJogFB}}: move joints by hand (hold to run).

**Behavior over time:** like every buffered motion block (see
[Function block behavior](Concepts-FunctionBlockBehavior)). The distance counts from the current
joint position, or from the target of the motion before it in the buffer; several relative
motions in a row add up.

{{figure fa_axes_relative}}

Three relative motions of J1 in the buffer: each starts at the target of the one before, so
+40°, +40° and −80° bring the joint back to its start.

**Important parameters:**

- `JointDistance`: only the joints with a value other than 0 move; leave the others at 0.
- No frame, configuration or turn number is needed – the joint target is unambiguous.
  `ToolNo` is the only Cartesian setting; the joint distance does not depend on it.
- `VelocityRate` is a percentage of the joint speed here, not of the TCP speed.
  `MoveTime`, the other dynamics and blending: see [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** the PLC does not know the joint limits – the robot controller checks them and
reports an error if the target lies outside. A large turn of a wrist joint can wind up cables or hoses on the tool.

<!-- parameters -->

## Examples

<!-- st Turn -->
Turn.ParCmd.JointDistance.J6 := 90.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveAxesRelativeFB

turn = MC_MoveAxesRelativeFB()
turn.ParCmd.JointDistance.J6 = 90.0
client.execute(turn, timeout=30.0)
```

### C++

```cpp
MC_MoveAxesRelativeFB turn;
turn.ParCmd.JointDistance.J6 = 90.0F;
client.execute(turn, 30.0);
```

## See also

{{fb MC_MoveAxesAbsoluteFB}} · {{fb MC_MoveDirectRelativeFB}} · {{fb MC_GroupJogFB}}
