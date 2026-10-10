## How it works

A linear motion like {{fb MC_MoveLinearAbsoluteFB}} that **switches a digital output byte at a
point of the path** – for gluing, dispensing or triggering a camera exactly where the TCP is,
without the delay of the PLC.

- The output: `Index` (byte address), `OutputBitmask` (only these bits are changed), `Value` (new
  value of the byte).
- Where it switches: `TriggerDistance` from the start of the motion, or from its end with
  `RelativePosition` = TRUE; `TriggerDelay` [ms] adds a time after that point (a delay alone counts
  from the start). With blending, start and end are those of the blended path.
- If the switching point lies outside the motion, the output is not switched and the block reports
  a warning (`CommandInterrupted`). How exactly the robot hits the point depends on the vendor.
- `TriggerDistance` is given in mm.
- Speed, buffering, blending, `ConfigMode` / `TurnMode`: as for every motion block, see
  [Motion parameters](Concepts-MotionParameters).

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

## See also

{{fb MC_MoveCircularCamFB}} · {{fb MC_WriteDigitalOutputsFB}} · [Triggers](Concepts-Triggers)
