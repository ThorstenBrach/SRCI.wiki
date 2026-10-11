## How it works

Like {{fb MC_MovePickPlaceLinearFB}}, but the transfer between the two auxiliary points is a fast
**point-to-point** motion; lifting and lowering are straight.

- Three segments in one command: up by `DepartOffset` from the current position, across to
  `TargetPosition` + `ApproachOffset`, down to `TargetPosition`. Offsets in tool or frame
  (`ReferenceType`).
- `AuxCornerDistance_1` / `_2` [mm] round off the two corners (0 = exact stop).
- `VelocityCoefficient` scales the speed of the up and down segments (1.0 = full). **Set it** – the
  start value 0 means minimum speed.
- `ReductionRate` [%] reduces the speed of the straight segments (100 = no reduction). Set it as well.
- Speed, blending, `ConfigMode` / `TurnMode` and `OriMode` as for every motion block, see
  [Motion parameters](Concepts-MotionParameters).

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

## See also

{{fb MC_MovePickPlaceLinearFB}}
