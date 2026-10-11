## How it works

Like {{fb MC_MoveApproachLinearFB}}, but the first segment to the auxiliary point
(`TargetPosition` + `Offset`) is a fast **point-to-point** motion; only the final approach is
straight.

- `Offset` (X, Y, Z, Rx, Ry, Rz) in the coordinate system chosen by `ReferenceType` (`TOOL`: along the
  tool, e.g. 100 mm along the gripper axis; `FRAME`: in frame `FrameNo`).
- `AuxCornerDistance` [mm] rounds off the corner at the auxiliary point (0 = exact stop there).
- `VelocityCoefficient` scales the speed of the second (straight) segment relative to `VelocityRate` (1.0 = same
  speed). **Set it** – the start value 0 means minimum speed.
- Speed, blending, `ConfigMode` / `TurnMode` and `OriMode` as for every motion block, see
  [Motion parameters](Concepts-MotionParameters). `OriMode` applies to the straight segment.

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

## See also

{{fb MC_MoveApproachLinearFB}} · {{fb MC_MoveDepartDirectFB}}
