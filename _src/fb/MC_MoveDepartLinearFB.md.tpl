## How it works

Leaves a position in **one command with two straight segments**: first straight out of the
current position by `Offset` (e.g. 100 mm up out of a fixture), then straight on to
`TargetPosition`. The robot calculates the auxiliary point after the first segment.

**When to use it:** after a pick, a joining or an insertion – the gripper must leave the part
along its axis before it may move sideways. Related blocks:

- {{fb MC_MoveDepartDirectFB}}: the second segment is point-to-point (faster, curved path).
- {{fb MC_MoveApproachLinearFB}}: the opposite – to a point before the target, then straight in.
- {{fb MC_MovePickPlaceLinearFB}}: depart, transfer and approach in one command.
- {{fb MC_MoveLinearRelativeFB}}: only the straight move out, as a separate motion.

{{figure am_approach_depart}}

**Behavior over time:** like every buffered motion block (see
[Function block behavior](Concepts-FunctionBlockBehavior)). The start is the current position, or
the target of the motion before it in the buffer. `Active` covers both segments; `Done` comes when
`TargetPosition` is reached.

**Important parameters:**

- `Offset` ({{type AuxOffset}}: X, Y, Z [mm], Rx, Ry, Rz [°]): how far the first segment leads
  out of the start. `ReferenceType` = `TOOL` (default): along the tool axes (e.g. `Offset.Z :=
  -100.0` = 100 mm back along the gripper axis); `FRAME`: along the axes of frame `FrameNo`.
- `TargetPosition`: absolute target of the command in the frame `FrameNo` with the tool `ToolNo`.
- `AuxCornerDistance` [mm]: rounds the corner at the auxiliary point; 0 (default) = exact stop.
- `VelocityCoefficient`: factor on `VelocityRate` for the departing segment.
  **The default 0 means minimum speed** – always set it (1.0 = same speed).
- `OriMode`, `ConfigMode` / `TurnMode`, speed, `MoveTime` and blending at the end: see
  [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** the offset is applied to the start position, so a wrong sign drives the tool into
the part. Check it once at low speed. Which segment the coefficient slows down can differ between
robots – check the vendor pages.

<!-- parameters -->

## Examples

<!-- st Depart -->
Depart.ParCmd.TargetPosition := NextPos;
Depart.ParCmd.Offset.Z := -100.0;
Depart.ParCmd.ReferenceType := ReferenceType.TOOL;
Depart.ParCmd.VelocityCoefficient := 0.3;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveDepartLinearFB

dep = MC_MoveDepartLinearFB()
dep.ParCmd.TargetPosition = next_pos
dep.ParCmd.Offset.Z = -100.0
dep.ParCmd.VelocityCoefficient = 0.3
client.execute(dep, timeout=60.0)
```

### C++

```cpp
MC_MoveDepartLinearFB dep;
dep.ParCmd.TargetPosition = next_pos;
dep.ParCmd.Offset.Z = -100.0F;
dep.ParCmd.VelocityCoefficient = 0.3F;
client.execute(dep, 60.0);
```

## See also

{{fb MC_MoveApproachLinearFB}} · {{fb MC_MoveDepartDirectFB}} · {{fb MC_MovePickPlaceLinearFB}}
