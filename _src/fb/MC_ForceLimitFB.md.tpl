## How it works

While `Enable` is TRUE, the robot **limits the force / torque** it applies during motions
(`ForceLimit` per axis [N / Nm], 0 = not limited). At the limit it keeps pressing towards the target
with the limit force and goes on when the obstacle is gone – no error, no abort.

- Sensor on the robot controller (or drive torques) or values from the PLC (`ConnectionMode`).
- `EmitterID` > 0: reaching the limit fires a trigger, e.g. for {{fb MC_ReactAtTriggerFB}}.
- `OutCmd.ForceStatus` shows whether the limit is reached.
- Not possible together with an active force control, force limit, hard-stop search, soft switch,
  collision detection or free drive.

<!-- parameters -->

## Examples

<!-- st Limit -->
Limit.ParCmd.ForceLimit[2] := 50.0;          // max. 50 N in Z
<!-- /st -->

### Python

```python
from srci.fb import MC_ForceLimitFB

lim = MC_ForceLimitFB()
lim.ParCmd.ForceLimit[2] = 50.0
client.enable(lim)
```

## See also

{{fb MC_ForceControlFB}} · {{fb MC_SetTriggerLimitFB}}
