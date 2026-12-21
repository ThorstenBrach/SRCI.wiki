## How it works

SearchHardStop moves the TCP **on a straight line** towards `ParCmd.Position` and stops as soon as
the robot **touches an obstacle**: when the watched value – torque, force, motor current or
following error – reaches the limit you give. The robot then stands and keeps pressing with this
limit. If there is no contact, the robot reaches `Position` and stops there.

{{figure bm_search_hard_stop}}

**When to use it:** to find the height of a part or of the top part of a stack, to detect whether a
part is there at all, to press a part against a mechanical stop for alignment, or to find an edge
by touching it. Place `Position` a bit **behind** the expected contact (below the surface): the
search then always ends either at the contact or at the end of the search distance. For a search
with a joint target use {{fb MC_SearchHardStopJFB}}; to only limit the force of a normal motion see
{{fb MC_ForceLimitFB}}.

**Important parameters:**

- `DetectionMode`: what is watched – `TORQUE` [Nm] (start value), `FORCE` [N],
  `ELECTRICAL_CURRENT` [A] or `FOLLOWING_ERROR` [mm].
- `DetectionVector[0..5]`: the limits for the watched value (per joint). **Set them** – the start
  value 0 would detect a contact at once. Torque, force and current accept only positive values; for
  the following error a positive or a negative limit chooses the direction.
- `Position` in frame `FrameNo` for tool `ToolNo`; `OriMode`, `ConfigMode`, `TurnMode` as for
  {{fb MC_MoveLinearAbsoluteFB}}.
- Speed: rates in %, negative (default) = default of the robot. Search slowly: the stop distance
  and the force at the contact grow with the speed. The robot controller may reduce the speed for
  the search by itself and reports this as information.

**Result:** the block ends with `Done` in both cases. `OutCmd.InClamping` TRUE means: contact found,
the robot stands at the obstacle. `Done` without `InClamping` means: the target was reached without
contact. Read the contact position with {{fb MC_ReadActualPositionFB}} (see the Python and C++ examples).

**Pitfalls:** the search is not possible while force control, force limit, soft switch, collision
detection or free drive is active. A new rising edge of `Execute` while the block is `Busy` is
ignored (this is intended: every command gets exactly one answer).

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

### C++

```cpp
MC_SearchHardStopFB s;
s.ParCmd.Position = below_surface;
s.ParCmd.DetectionMode = DetectionMode::FORCE;
s.ParCmd.DetectionVector.fill(20.0F);
client.execute(s, 60.0);
if (s.OutCmd.InClamping) {
    MC_ReadActualPositionFB read;
    std::printf("surface at %.2f\n", client.execute(read).OutCmd.ActualCartesianPosition.Z);
}
```

## See also

{{fb MC_SearchHardStopJFB}} · {{fb MC_ForceLimitFB}} · {{fb MC_ReadActualPositionFB}}
