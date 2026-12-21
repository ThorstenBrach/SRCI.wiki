## How it works

Moves **point-to-point** (all joints start and stop together, the TCP path is a curve) to a
position that the robot calculates from a reference position and an offset: target =
`ReferencePosition` shifted by `Offset`. It is the fast variant of {{fb MC_MoveLinearOffsetFB}}.

**When to use it:** to get near a taught point quickly – above a pick position, in front of a
machine door – when the path to it is free. The start position does not matter. Related blocks:

- {{fb MC_MoveLinearOffsetFB}}: the same target on a straight line.
- {{fb MC_MoveDirectRelativeFB}}: shift from the **current** position instead of a reference.
- {{fb MC_MoveApproachDirectFB}}: offset point and the straight final segment in one command.

{{figure am_target_modes}}

**Behavior over time:** like every buffered motion block, see
[Function block behavior](Concepts-FunctionBlockBehavior).

**Important parameters:**

- `ReferencePosition`: absolute position in the frame `FrameNo` with the tool `ToolNo`.
- `Offset` (X, Y, Z [mm], Rx, Ry, Rz [°]): the shift, including a change of orientation.
- `ReferenceType`: `TOOL` (default) = along the axes of the tool **at the reference position**;
  `FRAME` = along the axes of the frame `FrameNo`.
- `ConfigMode` / `TurnMode`: decide which arm configuration the robot uses for the target – with a
  point-to-point motion this matters more than with a linear one. `OriMode`, speed, `MoveTime` and
  blending: see [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** the curved path is not predictable in Cartesian space – do not use it close to
obstacles. Check the direction of the offset once at low speed.

<!-- parameters -->

## Examples

<!-- st Above -->
Above.ParCmd.ReferencePosition := PickPos;
Above.ParCmd.Offset.Z          := -150.0;          // 150 mm above the pick position (tool Z down)
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveDirectOffsetFB

above = MC_MoveDirectOffsetFB()
above.ParCmd.ReferencePosition = pick
above.ParCmd.Offset.Z = -150.0
client.execute(above, timeout=30.0)
```

### C++

```cpp
MC_MoveDirectOffsetFB above;
above.ParCmd.ReferencePosition = pick;
above.ParCmd.Offset.Z = -150.0F;
client.execute(above, 30.0);
```

## See also

{{fb MC_MoveLinearOffsetFB}} · {{fb MC_MoveDirectAbsoluteFB}} · {{fb MC_MoveDirectRelativeFB}}
