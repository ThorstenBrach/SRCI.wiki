## How it works

Leaves a position in **one command with two segments**: first **straight** out of the current
position by `Offset`, then **point-to-point** to `TargetPosition` – retract carefully, then
travel fast.

**When to use it:** after a pick or a placing, when the gripper must leave the part along its
axis, but the way to the next station is free. Related blocks:

- {{fb MC_MoveDepartLinearFB}}: both segments straight (predictable path, slower).
- {{fb MC_MoveApproachDirectFB}}: the opposite – point-to-point to a point before the target,
  then straight in.
- {{fb MC_MovePickPlaceDirectFB}}: depart, transfer and approach in one command.

{{figure am_approach_depart}}

**Behavior over time:** like every buffered motion block (see
[Function block behavior](Concepts-FunctionBlockBehavior)). The start is the current position, or
the target of the motion before it in the buffer. `Active` covers both segments; `Done` comes when
`TargetPosition` is reached.

**Important parameters:**

- `Offset` ({{type AuxOffset}}: X, Y, Z [mm], Rx, Ry, Rz [°]): length and direction of the
  straight segment. `ReferenceType` = `TOOL` (default): along the tool axes; `FRAME`: along the
  axes of frame `FrameNo`.
- `TargetPosition`: absolute target in the frame `FrameNo` with the tool `ToolNo`.
- `AuxCornerDistance` [mm]: rounds the transition at the auxiliary point; 0 (default) = exact stop.
- `VelocityCoefficient`: factor on `VelocityRate` for the straight segment.
  **The default 0 means minimum speed** – always set it (1.0 = same speed).
- `OriMode` applies to the straight segment. `ConfigMode` / `TurnMode`, speed, `MoveTime` and
  blending: see [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** the point-to-point segment is curved – keep the space between the auxiliary point
and the target free. Check the sign of the offset once at low speed.

<!-- parameters -->

## Examples

<!-- st Depart -->
Depart.ParCmd.TargetPosition := NextPos;
Depart.ParCmd.Offset.Z := -100.0;
Depart.ParCmd.VelocityCoefficient := 0.3;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveDepartDirectFB

dep = MC_MoveDepartDirectFB()
dep.ParCmd.TargetPosition = next_pos
dep.ParCmd.Offset.Z = -100.0
dep.ParCmd.VelocityCoefficient = 0.3
client.execute(dep, timeout=60.0)
```

### C++

```cpp
MC_MoveDepartDirectFB dep;
dep.ParCmd.TargetPosition = next_pos;
dep.ParCmd.Offset.Z = -100.0F;
dep.ParCmd.VelocityCoefficient = 0.3F;
client.execute(dep, 60.0);
```

## See also

{{fb MC_MoveDepartLinearFB}} · {{fb MC_MoveApproachDirectFB}} · {{fb MC_MovePickPlaceDirectFB}}
