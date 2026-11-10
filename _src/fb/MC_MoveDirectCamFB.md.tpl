## How it works

A point-to-point motion like {{fb MC_MoveDirectAbsoluteFB}} that **switches a digital output byte
at a point of the path** – the PTP counterpart of {{fb MC_MoveLinearCamFB}}. Use it when the path
between the points does not matter, but an output must switch at a defined place: a gripper that
opens shortly before the target, a camera trigger on the way.

- The output: `Index` (byte address), `OutputBitmask` (only these bits are changed), `Value` (new
  value of the byte).
- Where it switches: `TriggerDistance` [mm] from the start of the motion, or from its end with
  `RelativePosition` = TRUE; `TriggerDelay` [ms] adds a time after that point (a delay alone counts
  from the start). With blending, start and end are those of the blended path.
- A PTP path is not a straight line: the distance is measured along the path the TCP really takes,
  so the switching point is less easy to predict than with a linear motion. Check it once at low
  speed.
- If the switching point lies outside the motion, the output is not switched and the block reports
  a warning.
- Speed, buffering, blending, `ConfigMode` / `TurnMode`: as for every motion block, see
  [Motion parameters](Concepts-MotionParameters).

<!-- parameters -->

## Examples

<!-- st MoveCam -->
MoveCam.ParCmd.Position         := PlacePos;
MoveCam.ParCmd.Index            := 1;
MoveCam.ParCmd.OutputBitmask    := 2#0000_0010;
MoveCam.ParCmd.Value            := 2#0000_0000;   // gripper open
MoveCam.ParCmd.RelativePosition := TRUE;          // counted from the end of the motion
MoveCam.ParCmd.TriggerDistance  := 10.0;          // 10 mm before the target
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveDirectCamFB

move = MC_MoveDirectCamFB()
move.ParCmd.Position = place_pos
move.ParCmd.Index, move.ParCmd.OutputBitmask, move.ParCmd.Value = 1, 0b10, 0b00
move.ParCmd.RelativePosition = True
move.ParCmd.TriggerDistance = 10.0
client.execute(move, timeout=60.0)
```

## See also

{{fb MC_MoveLinearCamFB}} · {{fb MC_MoveDirectAbsoluteFB}} · [Triggers](Concepts-Triggers)
