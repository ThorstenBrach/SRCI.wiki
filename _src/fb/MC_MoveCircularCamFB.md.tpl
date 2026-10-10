## How it works

A circular motion like {{fb MC_MoveCircularAbsoluteFB}} (same `CircMode`, `AuxPoint`,
`EndPoint`, …) that **switches a digital output byte at a point of the arc**.

- The output: `Index` (byte address), `OutputBitmask` (only these bits are changed), `Value` (new
  value of the byte).
- Where it switches: `TriggerDistance` from the start of the motion, or from its end with
  `RelativePosition` = TRUE; `TriggerDelay` [ms] adds a time after that point (a delay alone counts
  from the start). With blending, start and end are those of the blended path.
- If the switching point lies outside the motion, the output is not switched and the block reports
  a warning (`CommandInterrupted`). How exactly the robot hits the point depends on the vendor.
- `TriggerDistance` is given in % of the arc.
- Speed, buffering, blending, `ConfigMode` / `TurnMode`: as for every motion block, see
  [Motion parameters](Concepts-MotionParameters).

<!-- parameters -->

## Examples

<!-- st ArcCam -->
ArcCam.ParCmd.CircMode := CircMode.BORDER;
ArcCam.ParCmd.AuxPoint := ArcMiddle;
ArcCam.ParCmd.EndPoint := ArcEnd;
ArcCam.ParCmd.Index := 1;
ArcCam.ParCmd.OutputBitmask := 2#0000_0001;
ArcCam.ParCmd.Value := 2#0000_0000;          // valve off ...
ArcCam.ParCmd.TriggerDistance := 90.0;      // ... at 90 % of the arc
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveCircularCamFB

arc = MC_MoveCircularCamFB()
arc.ParCmd.AuxPoint, arc.ParCmd.EndPoint = middle, end
arc.ParCmd.Index, arc.ParCmd.OutputBitmask, arc.ParCmd.Value = 1, 0b1, 0b0
arc.ParCmd.TriggerDistance = 90.0
client.execute(arc, timeout=60.0)
```

## See also

{{fb MC_MoveLinearCamFB}} · {{fb MC_MoveCircularAbsoluteFB}}
