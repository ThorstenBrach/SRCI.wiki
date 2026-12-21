## How it works

A linear motion like {{fb MC_MoveLinearAbsoluteFB}} that also **switches a digital output byte at
a point of the path**. The robot controller switches the output itself when the TCP passes the
point – without the delay of the PLC cycle and the communication, which can be several
millimetres at full speed.

**When to use it:** for gluing, dispensing or painting (valve on after the start, off before the
end), for a camera or a measurement at an exact place, for a gripper that opens shortly before the
target. Related blocks:

- {{fb MC_MoveCircularCamFB}} / {{fb MC_MoveDirectCamFB}}: the same for an arc or a
  point-to-point motion.
- {{fb MC_WriteDigitalOutputsFB}} with a trigger ([Triggers](Concepts-Triggers)): more flexible
  (several actions, other conditions), but needs more blocks.

{{figure am_cam}}

**Behavior over time:** like every buffered motion block (see
[Function block behavior](Concepts-FunctionBlockBehavior)). The output switches once during the
motion; `Done` comes when `Position` is reached. The output keeps its new value after the motion –
switch it back with the next cam block or with {{fb MC_WriteDigitalOutputsFB}}.

**Important parameters:**

- The output: `Index` is the byte address, `OutputBitmask` the bits that may change, `Value` their
  new state. Bits outside the mask keep their value.
- The point: `TriggerDistance` **[mm]** along the path, counted from the start
  (`RelativePosition` = FALSE, default) or back from the end (`RelativePosition` = TRUE).
  The robot supports at least one of the two references.
- `TriggerDelay` [ms] switches this time after the point is reached.
- With blending, start and end are those of the blended path.
- `Position`, `OriMode`, speed, `MoveTime`, `ConfigMode` / `TurnMode`: as for
  {{fb MC_MoveLinearAbsoluteFB}}, see [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** if the point does not lie on the motion (distance longer than the path), the output
is not switched and the block reports a warning (`WarningID`). How exactly the robot hits the point
depends on the vendor. Note the unit: here mm, in the circular and the PTP cam block %.

<!-- parameters -->

## Examples

<!-- st MoveCam -->
MoveCam.ParCmd.Position := GlueEnd;
MoveCam.ParCmd.Index := 1;
MoveCam.ParCmd.OutputBitmask := 2#0000_0001;
MoveCam.ParCmd.Value := 2#0000_0001;          // glue valve on
MoveCam.ParCmd.TriggerDistance := 20.0;      // 20 mm after the start
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveLinearCamFB

move = MC_MoveLinearCamFB()
move.ParCmd.Position = glue_end
move.ParCmd.Index, move.ParCmd.OutputBitmask, move.ParCmd.Value = 1, 0b1, 0b1
move.ParCmd.TriggerDistance = 20.0
client.execute(move, timeout=60.0)
```

### C++

```cpp
MC_MoveLinearCamFB move;
move.ParCmd.Position = glue_end;
move.ParCmd.Index = 1;
move.ParCmd.OutputBitmask = 0b1;
move.ParCmd.Value = 0b1;
move.ParCmd.TriggerDistance = 20.0F;
client.execute(move, 60.0);
```

## See also

{{fb MC_MoveCircularCamFB}} · {{fb MC_MoveDirectCamFB}} · {{fb MC_WriteDigitalOutputsFB}} · [Triggers](Concepts-Triggers)
