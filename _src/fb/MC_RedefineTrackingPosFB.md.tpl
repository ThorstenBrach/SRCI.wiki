## How it works

Tells the robot controller **where a detected part lies on the conveyor** and puts the user frame
`FrameNo` on it. From then on the robot controller moves this frame with the belt, so that
positions taught in this frame stay on the part. It is step 3 of conveyor tracking (see
{{fb MC_ActivateConveyorTrackingFB}} for the whole chain); the robot does not move.

The block is an **action** of the trigger system: it is executed by the robot controller at the
moment a trigger fires – typically a sensor or camera signal watched by
{{fb MC_SetTriggerRegisterFB}}. That is what makes the frame exact: it is placed at the moment of
the detection, without the delay of the PLC.

- `ListenerID` (> 0) = `EmitterID` of the trigger function that reports the part.
- `ProcessingMode`: `TRIGGER_ONCE` (default) for one part; `TRIGGER_MULTIPLE` to put the frame on
  every new part until you send the block again with `DEACTIVATE`. Other modes are refused by the
  library, so a `ListenerID` > 0 is always needed.
- Where the part lies, relative to the conveyor origin, comes from **real registers** of the robot
  controller: six registers from `StartIndexInitPosition` on (X, Y, Z [mm], Rx, Ry, Rz [°]) and the
  belt travel since the detection from register `IndexTrackingOffset` [mm]. A camera or the PLC
  writes them, e.g. with {{fb MC_WriteRealsFB}}, before the trigger fires.
- `InitObjectPosition` and `TrackingOffset` are the same values given directly; they belong to an
  immediate call without trigger (`ListenerID` = 0).
- Needs an enabled {{fb MC_ActivateConveyorTrackingFB}} for `ConveyorNo`.

{{figure fa_redefine_tracking}}

The part passes the sensor, the trigger fires, and the action places frame 5 on the part: at the
position from the registers plus the belt travel since the detection. From then on the frame moves
with the belt.

Behaviour: `CommandBuffered` (and `ParameterAccepted`) while the action waits for its trigger;
`OutCmd.InvocationCounter` counts how often it was executed, `OriginID` tells which trigger started
it. With `TRIGGER_ONCE` the block ends with `Done` after the first execution. The general rules are
on [Triggers](Concepts-Triggers).

Points to watch:

- Send this action **before** the trigger function that fires it, so it is waiting when the first
  part arrives.
- Reserve the frame number for tracking and do not use it for anything else at the same time.
- The library accepts register indexes 0 … 5 for `StartIndexInitPosition` and
  `IndexTrackingOffset`.

<!-- parameters -->

## Examples

<!-- st Redef -->
Redef.ProcessingMode := ProcessingMode.TRIGGER_MULTIPLE;
Redef.ParCmd.ConveyorNo := 1;
Redef.ParCmd.FrameNo := 5;
Redef.ParCmd.ListenerID := 4;          // fired by the part sensor
Redef.ParCmd.StartIndexInitPosition := 1;   // registers 1 ... 6: X ... Rz
Redef.ParCmd.IndexTrackingOffset := 0;      // register 0: belt travel
<!-- /st -->

### Python

```python
from srci.fb import MC_RedefineTrackingPosFB
from srci.types import ProcessingMode

redef = MC_RedefineTrackingPosFB()
redef.ProcessingMode = ProcessingMode.TRIGGER_MULTIPLE
redef.ParCmd.ConveyorNo, redef.ParCmd.FrameNo = 1, 5
redef.ParCmd.ListenerID = 4          # EmitterID of a SetTriggerRegister on the part sensor
client.start(redef)
```

### C++

```cpp
auto& redef = client.create<MC_RedefineTrackingPosFB>();
redef.ProcessingMode = ProcessingMode::TRIGGER_MULTIPLE;
redef.ParCmd.ConveyorNo = 1;
redef.ParCmd.FrameNo = 5;
redef.ParCmd.ListenerID = 4;         // EmitterID of a SetTriggerRegister on the part sensor
client.start(redef);
```

## See also

{{fb MC_SyncToConveyorFB}} · {{fb MC_SetTriggerRegisterFB}} · [Triggers](Concepts-Triggers)
