## How it works

Tells the robot **where a detected part lies on the conveyor** and assigns it to the user frame
`FrameNo`; from then on the robot moves this frame with the conveyor.

- `InitObjectPosition` (X, Y, Z [mm], Rx, Ry, Rz [°] relative to the conveyor origin) and
  `TrackingOffset` [mm] (how far the conveyor has moved since the detection).
- Usually fired by a trigger, e.g. a light barrier or camera on the robot controller
  (`ProcessingMode` `TRIGGER_ONCE` / `TRIGGER_MULTIPLE`, `ListenerID` > 0). Position and offset can then
  come from real registers of the robot (`StartIndexInitPosition`, `IndexTrackingOffset`).
- Needs an enabled {{fb MC_ActivateConveyorTrackingFB}}.

Conveyor tracking works in four steps: {{fb MC_ConfigureConveyorFB}} (or configuration on the robot)
→ {{fb MC_ActivateConveyorTrackingFB}} (stays enabled) → {{fb MC_RedefineTrackingPosFB}} when a part
is detected → {{fb MC_SyncToConveyorFB}} to follow the part; motions in the tracking frame are then
relative to the moving part.

<!-- parameters -->

## Examples

<!-- st Redef -->
Redef.ParCmd.ConveyorNo := 1;
Redef.ParCmd.FrameNo := 5;
Redef.ParCmd.ListenerID := 4;          // fired by the part sensor
<!-- /st -->

### Python

```python
from srci.fb import MC_RedefineTrackingPosFB

redef = MC_RedefineTrackingPosFB()
redef.ParCmd.ConveyorNo, redef.ParCmd.FrameNo = 1, 5
redef.ParCmd.ListenerID = 4          # EmitterID of a SetTriggerRegister on the part sensor
client.start(redef)
```

## See also

{{fb MC_SyncToConveyorFB}} · [Triggers](Concepts-Triggers)
