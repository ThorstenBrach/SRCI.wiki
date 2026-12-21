## How it works

A point-to-point motion like {{fb MC_MoveDirectAbsoluteFB}} that also **switches a digital output
byte at a point of the path** – the PTP counterpart of {{fb MC_MoveLinearCamFB}}. The robot
controller switches the output itself when the TCP passes the point, without the delay of the PLC.

**When to use it:** when the path between the points does not matter, but an output must switch on
the way: a gripper that opens shortly before the place position, a blow-off valve, a signal to a
machine that the robot is about to arrive. Related blocks:

- {{fb MC_MoveLinearCamFB}} / {{fb MC_MoveCircularCamFB}}: the same for a straight line or an arc.
- {{fb MC_WriteDigitalOutputsFB}} with a trigger ([Triggers](Concepts-Triggers)): more flexible.

{{figure am_cam}}

**Behavior over time:** like every buffered motion block (see
[Function block behavior](Concepts-FunctionBlockBehavior)). The output switches once and keeps its
new value; `Done` comes when `Position` is reached.

**Important parameters:**

- The output: `Index` (byte address), `OutputBitmask` (bits that may change), `Value` (their new
  state).
- The point: `TriggerDistance` **[%] of the motion**, counted from the start (`RelativePosition` =
  FALSE, default) or back from the end (`RelativePosition` = TRUE). The robot supports at least one
  of the two references.
- `TriggerDelay` [ms] switches this time after the point.
- With blending, start and end are those of the blended path.
- `Position`, speed, `MoveTime`, `ConfigMode` / `TurnMode`: as for
  {{fb MC_MoveDirectAbsoluteFB}}, see [Motion parameters](Concepts-MotionParameters). There is no
  `OriMode` – the orientation changes with the joints.

**Pitfalls:** the unit is % here, in {{fb MC_MoveLinearCamFB}} it is mm. A PTP path is not a
straight line, so the place where a percentage lies is less easy to predict – check it once at low
speed. A point outside the motion is not switched; the block reports a warning (`WarningID`).

<!-- parameters -->

## Examples

<!-- st MoveCam -->
MoveCam.ParCmd.Position         := PlacePos;
MoveCam.ParCmd.Index            := 1;
MoveCam.ParCmd.OutputBitmask    := 2#0000_0010;
MoveCam.ParCmd.Value            := 2#0000_0000;   // gripper open
MoveCam.ParCmd.RelativePosition := TRUE;          // counted from the end of the motion
MoveCam.ParCmd.TriggerDistance  := 5.0;           // 5 % before the target
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveDirectCamFB

move = MC_MoveDirectCamFB()
move.ParCmd.Position = place_pos
move.ParCmd.Index, move.ParCmd.OutputBitmask, move.ParCmd.Value = 1, 0b10, 0b00
move.ParCmd.RelativePosition = True
move.ParCmd.TriggerDistance = 5.0       # 5 % before the target
client.execute(move, timeout=60.0)
```

### C++

```cpp
MC_MoveDirectCamFB move;
move.ParCmd.Position = place_pos;
move.ParCmd.Index = 1;
move.ParCmd.OutputBitmask = 0b10;
move.ParCmd.Value = 0b00;
move.ParCmd.RelativePosition = true;
move.ParCmd.TriggerDistance = 5.0F;     // 5 % before the target
client.execute(move, 60.0);
```

## See also

{{fb MC_MoveLinearCamFB}} · {{fb MC_MoveCircularCamFB}} · {{fb MC_MoveDirectAbsoluteFB}} · [Triggers](Concepts-Triggers)
