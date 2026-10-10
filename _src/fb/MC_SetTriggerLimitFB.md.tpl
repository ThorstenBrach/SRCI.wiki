## How it works

A **trigger function** that fires its `EmitterID` when a physical value of the robot exceeds a
limit – joint current, force/torque, following error or temperature. Combined with
{{fb MC_ReactAtTriggerFB}} the robot can stop by itself on overload.

- `TriggerMode`: `JOINT_CURRENT` [mA], `FORCE` [Nm], `FOLLOWING_ERROR` [mm], `TEMPERATURE` [°C]; the
  robot supports at least one.
- `Data_1[i]` = limit that fires, `Data_2[i]` = limit that resets (`Data_1` ≥ `Data_2`); index 0 … 5 =
  axes 1 … 6, 6 … 11 = external axes (following error: only index 0).
- **999999 = do not watch this axis.** The start value is 0 for every entry – fill all entries you do
  not use with 999999.
- `OutCmd.Data` shows the current values while `Valid` is TRUE.
- `EmitterID` (1 … 127) names the actions it starts; a negative value stops them instead. The
  default 0 is not valid – set it.
- `ListenerID` > 0: the watching itself only starts when another trigger fires this ID.
- `ProcessingMode`: `TRIGGER_ONCE` (default) – fires once, then `Done`; `TRIGGER_MULTIPLE` – fires
  every time until the block is executed again with `DEACTIVATE`.
- `MonitoringActive` is TRUE while the condition is watched. `EvaluateStartCondition` = TRUE also
  fires if the condition is already met when watching starts.
- Concept, IDs and outputs of the actions: [Triggers](Concepts-Triggers).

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

## See also

{{fb MC_ReactAtTriggerFB}} · [Triggers](Concepts-Triggers)
