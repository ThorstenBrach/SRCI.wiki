## How it works

Leaves a position in **one command with two straight segments**: first straight away from the current
position by `Offset` (e.g. 100 mm up out of a fixture), then straight to `TargetPosition`.

- `Offset` (X, Y, Z, Rx, Ry, Rz) in the coordinate system chosen by `ReferenceType` (`TOOL`: along the
  tool, e.g. 100 mm along the gripper axis; `FRAME`: in frame `FrameNo`).
- `AuxCornerDistance` [mm] rounds off the corner at the auxiliary point (0 = exact stop there).
- `VelocityCoefficient` scales the speed of the first (departing) segment relative to `VelocityRate` (1.0 = same
  speed). **Set it** – the start value 0 means minimum speed.
- Speed, blending, `ConfigMode` / `TurnMode` and `OriMode` as for every motion block, see
  [Motion parameters](Concepts-MotionParameters).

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

## See also

{{fb MC_MoveApproachLinearFB}} · {{fb MC_MoveDepartDirectFB}}
