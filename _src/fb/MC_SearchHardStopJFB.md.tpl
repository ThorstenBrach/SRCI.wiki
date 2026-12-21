## How it works

SearchHardStopJ works like {{fb MC_SearchHardStopFB}}, but the target is a **joint position**
(`ParCmd.JointPosition`) and the joints move together to it (point-to-point). The robot stops as
soon as the watched value – torque, force, motor current or following error – reaches the limit you
give; it then stands and keeps pressing with this limit. Without contact it reaches the target.

{{figure bm_search_hard_stop}}

The animation shows the Cartesian variant; with SearchHardStopJ the TCP reaches the contact on the
curved path of a joint motion instead of a straight line.

**When to use it:** for a search that is easier to describe in joints – e.g. turning one axis
against a mechanical stop, or searching with a pose that was taught as joint values. When the
direction of the search in space matters (straight down onto a part), use
{{fb MC_SearchHardStopFB}}: a joint motion does not keep the TCP on a line.

**Important parameters:**

- `JointPosition`: the target in degrees (rotary axes) or mm (linear axes). Place it a bit behind
  the expected contact.
- `DetectionMode`: `TORQUE` [Nm] (start value), `FORCE` [N], `ELECTRICAL_CURRENT` [A] or
  `FOLLOWING_ERROR` [mm].
- `DetectionVector[0..5]`: the limits for the watched value (per joint). **Set them** – the start
  value 0 would detect a contact at once. Torque, force and current accept only positive values; for
  the following error a positive or a negative limit chooses the direction.
- Speed: rates in %, negative (default) = default of the robot. Search slowly. The robot
  controller may reduce the speed for the search by itself and reports this as information.

**Result:** `Done` in both cases; `OutCmd.InClamping` TRUE = contact found, the robot stands at the
obstacle; `Done` without `InClamping` = target reached without contact. `Progress` and
`RemainingDistance` show how far the motion has come.

**Pitfalls:** not possible while force control, force limit, soft switch, collision detection or
free drive is active. A new rising edge of `Execute` while the block is `Busy` is ignored (this is intended: every command gets exactly one answer).

<!-- parameters -->

## Examples

<!-- st Search -->
Search.ParCmd.JointPosition := Target;
Search.ParCmd.DetectionMode := DetectionMode.TORQUE;
Search.ParCmd.DetectionVector := Limits;
<!-- done -->
Touched := Search.OutCmd.InClamping;
<!-- /st -->

### Python

```python
from srci.fb import MC_SearchHardStopJFB
from srci.types import DetectionMode

s = MC_SearchHardStopJFB()
s.ParCmd.JointPosition = target
s.ParCmd.DetectionMode = DetectionMode.TORQUE
s.ParCmd.DetectionVector = [15.0] * 6
client.execute(s, timeout=60.0)
```

### C++

```cpp
MC_SearchHardStopJFB s;
s.ParCmd.JointPosition = target;
s.ParCmd.DetectionMode = DetectionMode::TORQUE;
s.ParCmd.DetectionVector.fill(15.0F);
client.execute(s, 60.0);
```

## See also

{{fb MC_SearchHardStopFB}} · {{fb MC_ForceLimitFB}}
