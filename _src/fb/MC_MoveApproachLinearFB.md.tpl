## How it works

Approaches a target in **one command with two straight segments**: first to an auxiliary point
`TargetPosition` + `Offset` (e.g. 100 mm above), then straight down to `TargetPosition`.

- `Offset` (X, Y, Z, Rx, Ry, Rz) in the coordinate system chosen by `ReferenceType` (`TOOL`: along the
  tool, e.g. 100 mm along the gripper axis; `FRAME`: in frame `FrameNo`).
- `AuxCornerDistance` [mm] rounds off the corner at the auxiliary point (0 = exact stop there).
- `VelocityCoefficient` scales the speed of the second (final) segment relative to `VelocityRate` (1.0 = same
  speed). **Set it** – the start value 0 means minimum speed.
- Speed, blending, `ConfigMode` / `TurnMode` and `OriMode` as for every motion block, see
  [Motion parameters](Concepts-MotionParameters).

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
app.ParCmd.VelocityCoefficient = 0.3
client.execute(app, timeout=60.0)
```

## See also

{{fb MC_MoveDepartLinearFB}} · {{fb MC_MoveApproachDirectFB}} · {{fb MC_MovePickPlaceLinearFB}}
