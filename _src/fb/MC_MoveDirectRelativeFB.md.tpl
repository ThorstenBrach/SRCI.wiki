## How it works

Moves the TCP **by a distance** (`ParCmd.Distance`: X, Y, Z [mm], Rx, Ry, Rz [°]) like
{{fb MC_MoveLinearRelativeFB}}, but **point-to-point**: the joints move together and the path in
space is a curve. The target is the same as with the linear variant; only the way to it differs.

**When to use it:** to move away by a known distance when the path does not matter – e.g. back
out of a machine area into free space. A point-to-point motion is usually faster and is not
blocked by singular positions on the way. Related blocks:

- {{fb MC_MoveLinearRelativeFB}}: the same distance on a straight line.
- {{fb MC_MoveDirectOffsetFB}}: shift from a **reference position** instead of the start.
- {{fb MC_MoveAxesRelativeFB}}: distance in joint values.

{{figure am_target_modes}}

**Behavior over time:** like every buffered motion block (see
[Function block behavior](Concepts-FunctionBlockBehavior)). The distance counts from the current
position, or from the target of the motion before it in the buffer; several relative motions in a
row add up.

**Important parameters:**

- `ReferenceType`:
  - `TOOL` (default): along the axes of the tool `ToolNo` – "move 50 mm along the tool axis".
    `FrameNo` is ignored.
  - `FRAME`: along the axes of the frame `FrameNo` – "move 50 mm up in the table frame".
- `ConfigMode` / `TurnMode`: which arm configuration the robot uses at the target. This block has
  no `OriMode` – the orientation changes with the joints.
- Speed, `MoveTime` and blending: see [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** the curved path can leave the straight line between start and target by a lot –
see the picture below. Use it only where the space around is free.

{{figure linear_vs_joint}}

<!-- parameters -->

## Examples

<!-- st Away -->
Away.ParCmd.Distance.X := -200.0;                  // 200 mm back along the tool X axis
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveDirectRelativeFB

away = MC_MoveDirectRelativeFB()
away.ParCmd.Distance.X = -200.0
client.execute(away, timeout=30.0)
```

### C++

```cpp
MC_MoveDirectRelativeFB away;
away.ParCmd.Distance.X = -200.0F;
client.execute(away, 30.0);
```

## See also

{{fb MC_MoveLinearRelativeFB}} · {{fb MC_MoveDirectAbsoluteFB}} · {{fb MC_MoveDirectOffsetFB}}
