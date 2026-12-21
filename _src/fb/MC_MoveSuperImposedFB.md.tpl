## How it works

MoveSuperImposed **adds an offset to a running motion** without interrupting it: the robot moves
on, and the remaining path – including the target – is shifted by `ParCmd.Offset`. The motion
blocks themselves do not change; the offset is laid on top of them.

{{figure bm_superimposed}}

**When to use it:** a correction measured during the motion – a camera finds the part 2 mm off, a
sensor measures the real height of a stack – that shall be applied without stopping. For an offset
that changes all the time (seam tracking) use {{fb MC_MoveSuperImposedDynamicFB}}. If the
correction is known before the motion starts, simply correct the target.

**Conditions:** the running motion must allow it – `Manipulation` = TRUE in its ParCmd (e.g.
{{fb MC_MoveLinearAbsoluteFB}}). Set it in every motion that may be corrected.

**Important parameters:**

- `Offset` (X, Y, Z [mm], Rx, Ry, Rz [°]) and `ReferenceType`: *TOOL* – the offset is applied in
  the coordinate system of tool `ToolNo` (`FrameNo` is ignored); *FRAME* – in the frame `FrameNo`.
- `VelocityDiffRate`, `AccelerationDiffRate`, `DecelerationDiffRate`, `JerkDiffRate` [%] limit the
  additional motion (within the limits of the robot). `VelocityDiffRate` ≤ 0 uses the speed of the
  superimposed motion. Note: the start value of the other three is 0, which means the internal
  minimum, although the field documentation names "< 0 = default" as the default – set -1 to get
  the default of the robot.
- `ProcessingMode` (input of the block, start value *PARALLEL*): *PARALLEL* – the offset applies to
  the current motion, `Done` when its shifted target is reached. *CONTINUOUS* – the offset stays
  over the following motions until the block is executed again with *DEACTIVATE*. *TRIGGER_ONCE*,
  *TRIGGER_CONTINUOUS*, *TRIGGER_MULTIPLE* – the offset is a trigger action, started by the
  `EmitterID` of a motion with the same `ListenerID` (> 0); see [Triggers](Concepts-Triggers).
  Other modes are refused by the block.

**Behavior over time:** `Active` while the offset is being applied, `Done` as described above. A
new MoveSuperImposed replaces the active offset. `OutCmd.Progress` and `RemainingDistance` show how
much of the offset is done; `InvocationCounter` and `OriginID` tell how often and by which trigger
a trigger action was started.

<!-- parameters -->

## Examples

<!-- st Shift -->
Shift.ParCmd.Offset.Y := 2.5;           // correction from a sensor
Shift.ParCmd.ReferenceType := ReferenceType.FRAME;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveSuperImposedFB

sup = MC_MoveSuperImposedFB()
sup.ParCmd.Offset.Y = 2.5
client.execute(sup, timeout=30.0)
```

### C++

```cpp
MC_MoveSuperImposedFB sup;
sup.ParCmd.Offset.Y = 2.5F;
client.execute(sup, 30.0);
```

## See also

{{fb MC_MoveSuperImposedDynamicFB}} · [Motion parameters](Concepts-MotionParameters) · [Triggers](Concepts-Triggers)
