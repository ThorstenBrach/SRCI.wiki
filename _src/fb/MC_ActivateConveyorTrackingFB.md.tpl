## How it works

Switches on **conveyor tracking** for `ConveyorNo` while `Enable` is TRUE; the robot does not move
yet. The block must stay enabled while parts are tracked.

- `ConnectionMode`: the encoder of the conveyor is connected to the robot controller
  (`RC_CONNECTED`) or to the PLC (`PLC_CONNECTED`).
- `OutCmd.TrackingStatus` shows the phases: enabled, waiting for synchronization, synchronizing,
  synchronous, desynchronizing, sync-out zone entered / left.

Conveyor tracking works in four steps: {{fb MC_ConfigureConveyorFB}} (or configuration on the robot)
→ {{fb MC_ActivateConveyorTrackingFB}} (stays enabled) → {{fb MC_RedefineTrackingPosFB}} when a part
is detected → {{fb MC_SyncToConveyorFB}} to follow the part; motions in the tracking frame are then
relative to the moving part.

<!-- parameters -->

## Examples

<!-- st Track -->
Track.ParCmd.ConveyorNo := 1;
<!-- done -->
Synchronous := Track.OutCmd.TrackingStatus.Synchronous;
<!-- /st -->

### Python

```python
from srci.fb import MC_ActivateConveyorTrackingFB

track = MC_ActivateConveyorTrackingFB()
track.ParCmd.ConveyorNo = 1
client.enable(track)
```

## See also

{{fb MC_ConfigureConveyorFB}} · {{fb MC_RedefineTrackingPosFB}} · {{fb MC_SyncToConveyorFB}}
