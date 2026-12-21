## How it works

A circular motion like {{fb MC_MoveCircularAbsoluteFB}} (same `CircMode`, `AuxPoint`, `EndPoint`,
`Angle`, `CircPlane`, `PathChoice`, `Tolerance`) that also **switches a digital output byte at a
point of the arc**. The robot controller switches the output itself when the TCP passes the point,
without the delay of the PLC.

**When to use it:** for round seams – glue or sealant along a radius, a nozzle that must close
shortly before the end of an arc, a camera shot at a certain angle. Related blocks:

- {{fb MC_MoveLinearCamFB}} / {{fb MC_MoveDirectCamFB}}: the same for a straight line or a
  point-to-point motion.
- {{fb MC_MoveCircularAbsoluteFB}}: the arc without output. The circle modes are explained there.

{{figure am_cam}}

**Behavior over time:** like every buffered motion block (see
[Function block behavior](Concepts-FunctionBlockBehavior)). The output switches once during the
arc and keeps its new value afterwards; `Done` comes at the end of the arc.

**Important parameters:**

- The output: `Index` (byte address), `OutputBitmask` (bits that may change), `Value` (their new
  state).
- The point: `TriggerDistance` **[%] of the arc**, counted from the start (`RelativePosition` =
  FALSE, default) or back from the end (`RelativePosition` = TRUE). The robot supports at least one
  of the two references.
- `TriggerDelay` [ms] switches this time after the point.
- With blending, start and end are those of the blended path.
- The arc: points are absolute in frame `FrameNo`; `OriMode`, speed, `MoveTime`,
  `ConfigMode` / `TurnMode`: see [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** the unit is % here, in {{fb MC_MoveLinearCamFB}} it is mm. A point outside the motion
is not switched; the block reports a warning (`WarningID`). This block has no `EmitterID`, so it
cannot start trigger actions. Support differs between robots; see the vendor pages.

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
arc.ParCmd.RelativePosition = True       # counted from the end of the arc ...
arc.ParCmd.TriggerDistance = 10.0        # ... 10 % before it
client.execute(arc, timeout=60.0)
```

### C++

```cpp
MC_MoveCircularCamFB arc;
arc.ParCmd.AuxPoint = middle;
arc.ParCmd.EndPoint = end;
arc.ParCmd.Index = 1;
arc.ParCmd.OutputBitmask = 0b1;
arc.ParCmd.Value = 0b0;
arc.ParCmd.RelativePosition = true;      // counted from the end of the arc ...
arc.ParCmd.TriggerDistance = 10.0F;      // ... 10 % before it
client.execute(arc, 60.0);
```

## See also

{{fb MC_MoveLinearCamFB}} · {{fb MC_MoveDirectCamFB}} · {{fb MC_MoveCircularAbsoluteFB}}
