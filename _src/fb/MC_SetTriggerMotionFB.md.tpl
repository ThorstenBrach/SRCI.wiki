## How it works

A **trigger function linked to a motion**: it watches one motion command and fires its `EmitterID`
at a defined point of that motion – after a share of the path, a distance, a speed or a time. The
robot controller switches exactly at that point, without the delay of the PLC. Typical uses: open a
glue or paint valve at 30 % of the path and close it 20 mm before the end, switch a gripper shortly
before the target, read a position or start a measurement on the way.

{{figure calc_trigger_motion}}

The chain (see [Triggers](Concepts-Triggers)):

1. The **action**, e.g. {{fb MC_WriteDigitalOutputsFB}} with `ListenerID` = 8 – sent first.
2. **This block** with `ListenerID` = 3 (the `EmitterID` of the motion) and `EmitterID[0]` = 8.
3. The **motion** with `EmitterID[0]` = 3. When it becomes active, it fires 3 and this block starts
   to watch it.

Conditions:

- `TriggerMode_1` – the start condition – and `TriggerParameter_1`. **Set it**: the default
  `UNDEFINED` is refused.
- `TriggerMode_2` and `TriggerParameter_2` – the stop condition; `UNDEFINED` (default) = none.
- Each condition is counted **from the start** (`START_POSITION_…`) or **before the target**
  (`TARGET_POSITION_…`), as distance in % of the path (`…_DISTANCE_PERCENT`) or in [mm]
  (`…_DISTANCE_ABSOLUTE`), as TCP speed in % or [mm/s] (`…_TCP_VELOCITY_…`), or as time in [ms]
  (`…_TIME_MS`). The parameter is always positive; "before the target" is expressed by the mode, not
  by a sign.
- `EmitterID[0..3]`: up to four IDs; > 0 starts, < 0 stops the actions with this ListenerID.

Behaviour: `ProcessingMode` `TRIGGER_ONCE` (default) watches one motion and then ends with `Done`;
`TRIGGER_MULTIPLE` watches every motion that fires its `ListenerID`, until you send the block again
with `DEACTIVATE`. `MonitoringActive` is TRUE while a motion is watched; `OutCmd.FollowID` identifies
this trigger in the `OriginID` of its actions.

Points to watch:

- Only motion commands can be watched – the `ListenerID` must be the `EmitterID` of a motion.
- Distances in mm do not work for every motion, e.g. axis motions; use percent or time there.
- Without a stop condition nothing switches back: an output that the action set stays on after the
  motion.

<!-- parameters -->

## Examples

<!-- st Glue -->
Glue.ParCmd.ListenerID := 3;                                   // EmitterID of the motion
Glue.ParCmd.TriggerMode_1 := TriggerCondition.START_POSITION_DISTANCE_PERCENT;
Glue.ParCmd.TriggerParameter_1 := 30.0;
Glue.ParCmd.TriggerMode_2 := TriggerCondition.TARGET_POSITION_DISTANCE_ABSOLUTE;
Glue.ParCmd.TriggerParameter_2 := 20.0;                        // 20 mm before the target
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
trig.ParCmd.TriggerMode_2 = TriggerCondition.TARGET_POSITION_DISTANCE_ABSOLUTE
trig.ParCmd.TriggerParameter_2 = 20.0          # 20 mm before the target
trig.ParCmd.EmitterID[0] = 8                   # starts the action with ListenerID 8
client.start(trig)
```

### C++

```cpp
auto& trig = client.create<MC_SetTriggerMotionFB>();
trig.ParCmd.ListenerID = 3;                    // the motion has EmitterID[0] = 3
trig.ParCmd.TriggerMode_1 = TriggerCondition::START_POSITION_DISTANCE_PERCENT;
trig.ParCmd.TriggerParameter_1 = 30.0F;
trig.ParCmd.TriggerMode_2 = TriggerCondition::TARGET_POSITION_DISTANCE_ABSOLUTE;
trig.ParCmd.TriggerParameter_2 = 20.0F;        // 20 mm before the target
trig.ParCmd.EmitterID[0] = 8;                  // starts the action with ListenerID 8
client.start(trig);
```

## See also

[Triggers](Concepts-Triggers) · {{fb MC_WriteDigitalOutputsFB}} · {{fb MC_MoveLinearCamFB}}
