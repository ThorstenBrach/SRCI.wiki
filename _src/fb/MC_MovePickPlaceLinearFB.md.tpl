## How it works

A complete **pick or place motion in one command**, with three straight segments: up out of the
current position by `DepartOffset`, across to the point `TargetPosition` + `ApproachOffset`, and
down into `TargetPosition`. The robot calculates both auxiliary points; the PLC sends one target
and two offsets.

**When to use it:** for the typical "lift – transfer – lower" cycle between two stations, when the
transfer must follow a straight, predictable line (e.g. close to fixtures or through a narrow
gap). It replaces three separate motion blocks and gives the robot the whole path at once, so it
can round the corners without stopping. Related blocks:

- {{fb MC_MovePickPlaceDirectFB}}: the transfer is point-to-point (faster, curved).
- {{fb MC_MoveDepartLinearFB}} / {{fb MC_MoveApproachLinearFB}}: only the first or the last part.
- [Pick and place guide](Guide-PickAndPlace): the complete cycle with gripper and step chain.

{{figure am_pick_place}}

**Behavior over time:** like every buffered motion block (see
[Function block behavior](Concepts-FunctionBlockBehavior)). `Active` covers all three segments;
`Done` comes when `TargetPosition` is reached. Switch the gripper after `Done` (or with a trigger,
see [Triggers](Concepts-Triggers)).

**Important parameters:**

- `DepartOffset` ({{type AuxOffset}}): first auxiliary point, relative to the **start** position.
- `ApproachOffset` ({{type AuxOffset}}): second auxiliary point, relative to `TargetPosition`.
- `ReferenceType`: `TOOL` (default) = the offsets act along the tool axes (`Z := -100.0` = 100 mm
  back along a gripper axis that points into the part); `FRAME` = along the axes of frame `FrameNo`.
- `AuxCornerDistance_1` / `AuxCornerDistance_2` [mm]: round the corner at the first / second
  auxiliary point. 0 (default) = the robot stops exactly there.
- `VelocityCoefficient`: factor on `VelocityRate` for the lifting and lowering segments.
  **The default 0 means minimum speed** – always set it.
- `OriMode`, `ConfigMode` / `TurnMode`, speed, `MoveTime` and blending at the end: see
  [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** both offsets usually have the same sign (both "up"). With a large corner distance the
path leaves the straight lines early – keep it smaller than the offsets so that the part is free of
the fixture before the robot moves sideways. Support of this block differs between robots; see the
vendor pages.

<!-- parameters -->

## Examples

<!-- st PickPlace -->
PickPlace.ParCmd.TargetPosition := PlacePos;
PickPlace.ParCmd.DepartOffset.Z := -100.0;
PickPlace.ParCmd.ApproachOffset.Z := -100.0;
PickPlace.ParCmd.VelocityCoefficient := 0.3;
<!-- /st -->

### Python

```python
from srci.fb import MC_MovePickPlaceLinearFB

pp = MC_MovePickPlaceLinearFB()
pp.ParCmd.TargetPosition = place
pp.ParCmd.DepartOffset.Z = pp.ParCmd.ApproachOffset.Z = -100.0
pp.ParCmd.AuxCornerDistance_1 = pp.ParCmd.AuxCornerDistance_2 = 30.0
pp.ParCmd.VelocityCoefficient = 0.3
client.execute(pp, timeout=60.0)
```

### C++

```cpp
MC_MovePickPlaceLinearFB pp;
pp.ParCmd.TargetPosition = place;
pp.ParCmd.DepartOffset.Z = pp.ParCmd.ApproachOffset.Z = -100.0F;
pp.ParCmd.AuxCornerDistance_1 = pp.ParCmd.AuxCornerDistance_2 = 30.0F;
pp.ParCmd.VelocityCoefficient = 0.3F;
client.execute(pp, 60.0);
```

## See also

{{fb MC_MovePickPlaceDirectFB}} · {{fb MC_MoveApproachLinearFB}} · {{fb MC_MoveDepartLinearFB}}
