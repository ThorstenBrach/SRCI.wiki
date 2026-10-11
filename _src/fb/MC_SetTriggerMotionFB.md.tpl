## How it works

A **trigger function linked to a motion**: it fires its `EmitterID` at a point of the motion – e.g.
switch a glue valve on at 30 % of the path and off 20 mm before the end.

- `ListenerID` = `EmitterID` of the motion block it watches (only motion blocks).
- `TriggerMode_1` (start) and `TriggerMode_2` (stop, `UNDEFINED` = none): distance in % or mm, TCP
  speed in % or mm/s, or time in ms – counted from the start (`START_…`) or before the target
  (`TARGET_…`); `TriggerParameter_1` / `_2` give the values. **Set `TriggerMode_1`** – there is no
  valid start value.
- `EmitterID[i]` > 0 starts, < 0 stops the actions with this ListenerID.
- Without a stop condition, the action stays active after the motion.

<!-- parameters -->

## Examples

<!-- st Glue -->
Glue.ParCmd.ListenerID := 3;                                   // EmitterID of the motion
Glue.ParCmd.TriggerMode_1 := TriggerCondition.START_POSITION_DISTANCE_PERCENT;
Glue.ParCmd.TriggerParameter_1 := 30.0;
Glue.ParCmd.EmitterID[0] := 8;                                 // action: glue valve
<!-- /st -->

### Python

```python
from srci.fb import MC_SetTriggerMotionFB
from srci.types import TriggerCondition

trig = MC_SetTriggerMotionFB()
trig.ParCmd.ListenerID = 3                     # the motion has EmitterID[0] = 3
trig.ParCmd.TriggerMode_1 = TriggerCondition.START_POSITION_DISTANCE_PERCENT
trig.ParCmd.TriggerParameter_1 = 30.0
trig.ParCmd.EmitterID[0] = 8                   # starts the action with ListenerID 8
client.start(trig)
```

## See also

[Triggers](Concepts-Triggers) · {{fb MC_MoveLinearCamFB}}
