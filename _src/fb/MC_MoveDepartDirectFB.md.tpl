## How it works

Like {{fb MC_MoveDepartLinearFB}}, but after the straight departing segment the robot moves
**point-to-point** to `TargetPosition` – retract carefully, then travel fast.

- `Offset` (X, Y, Z, Rx, Ry, Rz) in the coordinate system chosen by `ReferenceType` (`TOOL`: along the
  tool, e.g. 100 mm along the gripper axis; `FRAME`: in frame `FrameNo`).
- `AuxCornerDistance` [mm] rounds off the corner at the auxiliary point (0 = exact stop there).
- `VelocityCoefficient` scales the speed of the first (straight) segment relative to `VelocityRate` (1.0 = same
  speed). **Set it** – the start value 0 means minimum speed.
- Speed, blending, `ConfigMode` / `TurnMode` and `OriMode` as for every motion block, see
  [Motion parameters](Concepts-MotionParameters). `OriMode` applies to the straight segment.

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

## See also

{{fb MC_MoveDepartLinearFB}} · {{fb MC_MoveApproachDirectFB}}
