## How it works

Like {{fb MC_SearchHardStopFB}}, but the target is a **joint position** (`JointPosition`) and the
joints move together (point-to-point).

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

## See also

{{fb MC_SearchHardStopFB}}
