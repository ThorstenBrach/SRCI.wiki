## How it works

A **trigger function** that watches a physical value of the robot – joint current, force/torque,
following error or temperature – and fires its `EmitterID` when the value exceeds a limit. The
actions with this `ListenerID` then run at once in the robot controller. Combined with
{{fb MC_ReactAtTriggerFB}} the robot stops by itself on an overload; combined with
{{fb MC_WriteDigitalOutputsFB}} it switches a signal exactly at the moment of the overload.

{{figure calc_trigger_limit}}

- `TriggerMode`: `JOINT_CURRENT` [mA], `FORCE` [Nm], `FOLLOWING_ERROR` [mm] (distance of the robot
  from the calculated path) or `TEMPERATURE` [°C]. The default `INVALID` must be changed; a robot
  supports at least one of the modes.
- `Data_1[i]`: the limit – above it the trigger fires and the actions start.
- `Data_2[i]`: the reset limit – below it the actions are stopped again. Keep `Data_1` ≥ `Data_2`;
  the gap is a hysteresis, so that a value that wobbles around the limit does not fire again and
  again.
- Index 0 … 5 = axes 1 … 6, index 6 … 11 = external axes 1 … 6. For `FOLLOWING_ERROR` only index 0 is
  used.
- **999999 = do not watch this entry.** In the library every entry starts with 0, which would fire at
  once – fill all entries you do not use with 999999.
- `OutCmd.Data` shows the current values of the watched quantity.

The IDs:

- `EmitterID` (1 … 127) starts the actions with this `ListenerID`; a negative value stops them. The
  default 0 does not connect anything – set it.
- `ListenerID` > 0: the watching itself only starts when another trigger fires this ID, e.g. only
  during one motion.

Behaviour: `ProcessingMode` `TRIGGER_ONCE` (default) fires once and then ends with `Done`;
`TRIGGER_MULTIPLE` fires every time the value crosses `Data_1` again, until you send the block with
`DEACTIVATE`. `MonitoringActive` is TRUE while the value is watched. `EvaluateStartCondition` = TRUE
also fires if the value is already above the limit when watching starts. Concept and rules:
[Triggers](Concepts-Triggers).

Points to watch:

- Send the actions first, then this block.
- Find realistic limits by reading the values in normal operation first (`OutCmd.Data`); a limit
  close to normal values fires during fast motions.
- This is no replacement for the safety functions or the collision detection of the robot.

<!-- parameters -->

## Examples

<!-- st Limit -->
Limit.ParCmd.TriggerMode := TriggerModeLimit.FORCE;
Limit.ParCmd.Data_1 := Limits;       // 999999 for unused entries
Limit.ParCmd.Data_2 := Resets;
Limit.ParCmd.EmitterID := 3;
<!-- /st -->

### Python

```python
from srci.fb import MC_SetTriggerLimitFB
from srci.types import TriggerModeLimit

lim = MC_SetTriggerLimitFB()
lim.ParCmd.TriggerMode = TriggerModeLimit.JOINT_CURRENT
lim.ParCmd.Data_1 = [999999.0] * 12
lim.ParCmd.Data_2 = [999999.0] * 12
lim.ParCmd.Data_1[1], lim.ParCmd.Data_2[1] = 8000.0, 6000.0   # J2: fire above 8 A, reset below 6 A
lim.ParCmd.EmitterID = 3
client.start(lim)
```

### C++

```cpp
auto& lim = client.create<MC_SetTriggerLimitFB>();
lim.ParCmd.TriggerMode = TriggerModeLimit::JOINT_CURRENT;
lim.ParCmd.Data_1.fill(999999.0F);
lim.ParCmd.Data_2.fill(999999.0F);
lim.ParCmd.Data_1[1] = 8000.0F;       // J2: fire above 8 A ...
lim.ParCmd.Data_2[1] = 6000.0F;       // ... reset below 6 A
lim.ParCmd.EmitterID = 3;
client.start(lim);
```

## See also

{{fb MC_ReactAtTriggerFB}} · {{fb MC_ForceLimitFB}} · [Triggers](Concepts-Triggers)
