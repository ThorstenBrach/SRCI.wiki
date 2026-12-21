## How it works

A complete **pick or place motion in one command**: straight up out of the current position by
`DepartOffset`, a fast **point-to-point** transfer to `TargetPosition` + `ApproachOffset`, and
straight down into `TargetPosition`. Lifting and lowering are straight, only the transfer is
joint-interpolated.

**When to use it:** for the "lift – transfer – lower" cycle when the space between the stations is
free and cycle time counts. Related blocks:

- {{fb MC_MovePickPlaceLinearFB}}: the transfer is a straight line (predictable path).
- {{fb MC_MoveDepartDirectFB}} / {{fb MC_MoveApproachDirectFB}}: only the first or the last part.
- [Pick and place guide](Guide-PickAndPlace): the complete cycle with gripper and step chain.

{{figure am_pick_place}}

**Behavior over time:** like every buffered motion block (see
[Function block behavior](Concepts-FunctionBlockBehavior)). `Active` covers all three segments;
`Done` comes when `TargetPosition` is reached.

**Important parameters:**

- `DepartOffset` ({{type AuxOffset}}): first auxiliary point, relative to the **start** position;
  `ApproachOffset`: second auxiliary point, relative to `TargetPosition`.
- `ReferenceType`: `TOOL` (default) = offsets along the tool axes; `FRAME` = along frame `FrameNo`.
- `AuxCornerDistance_1` / `AuxCornerDistance_2` [mm]: round the corners at the two auxiliary
  points; 0 (default) = exact stop.
- `VelocityCoefficient` (factor) and `ReductionRate` [%]: both define the speed of the straight
  segments relative to `VelocityRate`. They start with `VelocityCoefficient` 1.0 and
  `ReductionRate` 100 % (no reduction); lower `ReductionRate`, e.g. to 30 %, for slow vertical
  segments. How the robot combines the
  two values can differ; check the vendor pages and test at low speed.
- `OriMode`, `ConfigMode` / `TurnMode`, speed, `MoveTime` and blending at the end: see
  [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** the transfer is curved and can bulge out of the straight line between the two
auxiliary points – keep the space free. Keep the corner distances smaller than the offsets, so that
the part has left the fixture before the robot turns away.

<!-- parameters -->

## Examples

<!-- st PickPlace -->
PickPlace.ParCmd.TargetPosition := PlacePos;
PickPlace.ParCmd.DepartOffset.Z := -100.0;
PickPlace.ParCmd.ApproachOffset.Z := -100.0;
PickPlace.ParCmd.VelocityCoefficient := 1.0;
PickPlace.ParCmd.ReductionRate := 30.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_MovePickPlaceDirectFB

pp = MC_MovePickPlaceDirectFB()
pp.ParCmd.TargetPosition = place
pp.ParCmd.DepartOffset.Z = pp.ParCmd.ApproachOffset.Z = -100.0
pp.ParCmd.VelocityCoefficient, pp.ParCmd.ReductionRate = 1.0, 30.0
client.execute(pp, timeout=60.0)
```

### C++

```cpp
MC_MovePickPlaceDirectFB pp;
pp.ParCmd.TargetPosition = place;
pp.ParCmd.DepartOffset.Z = pp.ParCmd.ApproachOffset.Z = -100.0F;
pp.ParCmd.VelocityCoefficient = 1.0F;
pp.ParCmd.ReductionRate = 30.0F;
client.execute(pp, 60.0);
```

## See also

{{fb MC_MovePickPlaceLinearFB}} · {{fb MC_MoveApproachDirectFB}} · {{fb MC_MoveDepartDirectFB}}
