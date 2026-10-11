## How it works

Moves **linearly** towards `Position` and stops as soon as the robot **touches an obstacle** – to find
the height of a part or surface, or to press against a stop.

- `DetectionMode` chooses what is watched: `TORQUE` [Nm], `FORCE` [N], `ELECTRICAL_CURRENT` [A] or
  `FOLLOWING_ERROR` [mm]; `DetectionVector` gives the limit per joint. **Set it** – the start value 0
  would detect at once.
- `OutCmd.InClamping` TRUE: contact detected, the robot stands and presses with the limit.
  `Done` without `InClamping`: the target was reached without contact.
- The robot may reduce the speed for the search (it reports an info).
- Not possible while force control, force limit, soft switch, collision detection or free drive is
  active.

<!-- parameters -->

## Examples

<!-- st Search -->
Search.ParCmd.Position := BelowSurface;
Search.ParCmd.DetectionMode := DetectionMode.FORCE;
Search.ParCmd.DetectionVector := Limits;
<!-- done -->
Touched := Search.OutCmd.InClamping;
<!-- /st -->

### Python

```python
from srci.fb import MC_SearchHardStopFB, MC_ReadActualPositionFB
from srci.types import DetectionMode

s = MC_SearchHardStopFB()
s.ParCmd.Position = below_surface
s.ParCmd.DetectionMode = DetectionMode.FORCE
s.ParCmd.DetectionVector = [20.0] * 6
client.execute(s, timeout=60.0)
if s.OutCmd.InClamping:
    print("surface at", client.execute(MC_ReadActualPositionFB()).OutCmd.ActualCartesianPosition.Z)
```

## See also

{{fb MC_SearchHardStopJFB}} · {{fb MC_ForceLimitFB}}
