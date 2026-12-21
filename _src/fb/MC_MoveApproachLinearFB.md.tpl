## How it works

Moves the TCP to a target in **one command with two straight segments**. The robot first moves
to an auxiliary point that lies before the target (`TargetPosition` shifted by `Offset`, e.g.
100 mm above the part), then straight into `TargetPosition`. The robot controller calculates the
auxiliary point; the PLC only sends the target and the offset.

**When to use it:** for the last part of a pick or a joining motion – the gripper must come in
straight along its axis, but you do not want to teach or calculate a second point. Related blocks:

- {{fb MC_MoveApproachDirectFB}}: the first segment is point-to-point (faster, curved path).
- {{fb MC_MoveDepartLinearFB}}: the opposite – straight out first, then to the next target.
- {{fb MC_MovePickPlaceLinearFB}}: depart, transfer and approach in one command.
- {{fb MC_MoveLinearOffsetFB}}: only the auxiliary point as a separate motion.

{{figure am_approach_depart}}

**Behavior over time:** like every buffered motion block (see
[Function block behavior](Concepts-FunctionBlockBehavior)). The robot does not report the
auxiliary point: `Active` stays TRUE over both segments, `Done` comes when `TargetPosition` is
reached. `OutCmd.Progress` and `OutCmd.RemainingDistance` (if the robot supports them) refer to the
whole command.

**Important parameters:**

- `TargetPosition`: absolute target in the frame `FrameNo` with the tool `ToolNo`.
- `Offset` ({{type AuxOffset}}: X, Y, Z [mm], Rx, Ry, Rz [°]): position of the auxiliary point
  relative to the target. `ReferenceType` = `TOOL` (default): along the tool axes at the target –
  with a gripper whose Z axis points into the part, `Offset.Z := -100.0` means 100 mm back along the
  gripper axis. `FRAME`: along the axes of frame `FrameNo`.
- `AuxCornerDistance` [mm]: the corner at the auxiliary point is rounded within this distance.
  0 (default) = the robot stops exactly at the auxiliary point.
- `VelocityCoefficient`: factor on `VelocityRate` for the second (final) segment, e.g. 0.3 = 30 %.
  **The default 0 means minimum speed** – always set it (1.0 = same speed as the first segment).
- `OriMode`, `ConfigMode` / `TurnMode`, speed, `MoveTime` and blending at the end: as for every
  motion block, see [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** the sign of the offset depends on the tool axes – check the direction once at low
speed. Not every robot supports this block or all reference types; see the vendor pages.

<!-- parameters -->

## Examples

<!-- st Approach -->
Approach.ParCmd.TargetPosition := PickPos;
Approach.ParCmd.Offset.Z := -100.0;          // 100 mm before the target, along the tool
Approach.ParCmd.ReferenceType := ReferenceType.TOOL;
Approach.ParCmd.VelocityCoefficient := 0.3;     // last segment at 30 %
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveApproachLinearFB

app = MC_MoveApproachLinearFB()
app.ParCmd.TargetPosition = pick
app.ParCmd.Offset.Z = -100.0
app.ParCmd.AuxCornerDistance = 20.0     # no stop at the auxiliary point
app.ParCmd.VelocityCoefficient = 0.3
client.execute(app, timeout=60.0)
```

### C++

```cpp
MC_MoveApproachLinearFB app;
app.ParCmd.TargetPosition = pick;
app.ParCmd.Offset.Z = -100.0F;
app.ParCmd.AuxCornerDistance = 20.0F;   // no stop at the auxiliary point
app.ParCmd.VelocityCoefficient = 0.3F;
client.execute(app, 60.0);
```

## See also

{{fb MC_MoveDepartLinearFB}} · {{fb MC_MoveApproachDirectFB}} · {{fb MC_MovePickPlaceLinearFB}}
