## How it works

Moves to a target in **one command with two segments**: a fast **point-to-point** motion to an
auxiliary point before the target (`TargetPosition` shifted by `Offset`), then a **straight**
final segment into `TargetPosition`. The robot calculates the auxiliary point.

**When to use it:** the robot comes from far away and the path to the area of the part does not
matter, but the last centimetres must be straight along the gripper axis – the typical pick.
Related blocks:

- {{fb MC_MoveApproachLinearFB}}: both segments straight (predictable path, slower).
- {{fb MC_MoveDepartDirectFB}}: the opposite – straight out, then point-to-point away.
- {{fb MC_MovePickPlaceDirectFB}}: depart, transfer and approach in one command.

{{figure am_approach_depart}}

**Behavior over time:** like every buffered motion block (see
[Function block behavior](Concepts-FunctionBlockBehavior)). `Active` covers both segments; `Done`
comes when `TargetPosition` is reached.

**Important parameters:**

- `TargetPosition`: absolute target in the frame `FrameNo` with the tool `ToolNo`.
- `Offset` ({{type AuxOffset}}: X, Y, Z [mm], Rx, Ry, Rz [°]) relative to the target.
  `ReferenceType` = `TOOL` (default): along the tool axes at the target (e.g. `Offset.Z := -100.0`
  = 100 mm back along the gripper axis); `FRAME`: along the axes of frame `FrameNo`.
- `AuxCornerDistance` [mm]: rounds the transition at the auxiliary point; 0 (default) = exact stop.
- `VelocityCoefficient`: factor on `VelocityRate` for the second (straight) segment.
  **The default 0 means minimum speed** – always set it (1.0 = same speed).
- `OriMode` applies to the straight segment. `ConfigMode` / `TurnMode`, speed, `MoveTime` and
  blending: see [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** the point-to-point segment is not a straight line – make sure that the space between
the start and the auxiliary point is free. Check the sign of the offset once at low speed.

<!-- parameters -->

## Examples

<!-- st Approach -->
Approach.ParCmd.TargetPosition := PickPos;
Approach.ParCmd.Offset.Z := -100.0;
Approach.ParCmd.VelocityCoefficient := 0.3;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveApproachDirectFB

app = MC_MoveApproachDirectFB()
app.ParCmd.TargetPosition = pick
app.ParCmd.Offset.Z = -100.0
app.ParCmd.VelocityCoefficient = 0.3
client.execute(app, timeout=60.0)
```

### C++

```cpp
MC_MoveApproachDirectFB app;
app.ParCmd.TargetPosition = pick;
app.ParCmd.Offset.Z = -100.0F;
app.ParCmd.VelocityCoefficient = 0.3F;
client.execute(app, 60.0);
```

## See also

{{fb MC_MoveApproachLinearFB}} · {{fb MC_MoveDepartDirectFB}} · {{fb MC_MovePickPlaceDirectFB}}
