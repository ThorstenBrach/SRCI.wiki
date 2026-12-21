## How it works

**Synchronizes the robot with a part on the conveyor.** The robot catches up with the tracking
frame `FrameNo` – the frame that {{fb MC_RedefineTrackingPosFB}} has put on the part – and then moves
with it. While it is synchronous (`OutCmd.InSync`), every motion programmed in this frame is relative
to the moving part: a linear motion "down to the part, 0 mm" stays on the part although the belt
moves. It is step 4 of conveyor tracking (the whole chain: {{fb MC_ActivateConveyorTrackingFB}}).

{{figure calc_conveyor_tracking}}

When synchronization starts is set by `SyncInMode`:

| `SyncInMode` | Start |
|---|---|
| `IN_SYNC_IN_ZONE` (default) | when the part enters the sync-in zone of {{fb MC_ConfigureConveyorFB}} |
| `AFTER_DISTANCE` | a distance `SyncInParameter` [mm] after the command has started |
| `AFTER_TIME` | a time `SyncInParameter` [ms] after the command has started |
| `IMMEDIATELY` | at once |

In the last three modes the sync-in zone is ignored. `MaxVelocity` and `MaxAcceleration` limit the
catching-up (0 = limits of the robot controller); a limit must be **above the belt speed**, otherwise
the robot never catches up. With `ListenerID` > 0 the synchronization starts when that trigger fires.

Behaviour: an Enable block (see [Function block behavior](Concepts-FunctionBlockBehavior)).
`CommandBuffered` while it waits, `Active` and `Enabled` while the function runs,
`OutCmd.InSync` while the TCP moves synchronously. The phases in between (waiting, synchronizing,
desynchronizing) are shown in `OutCmd.TrackingStatus` of {{fb MC_ActivateConveyorTrackingFB}}.

Typical cycle: enable the block, wait for `InSync`, send the motions in `FrameNo` (approach, grip,
depart), then a motion in another frame takes the part away. The robot controller ends the
synchronization when a motion uses another frame, when the frame is written, or when the part
leaves the sync-out zone.

Points to watch:

- Start the motions in the tracking frame only after `InSync`; before that the robot does not
  follow the part yet.
- Plan the work so that it is finished before the sync-out zone – the robot cannot follow the part
  beyond `EndDistance`.

<!-- parameters -->

## Examples

<!-- st Sync -->
Sync.ParCmd.ConveyorNo := 1;
Sync.ParCmd.FrameNo := 5;
<!-- done -->
// now move in frame 5 to the part
<!-- /st -->

### Python

```python
from srci.fb import MC_SyncToConveyorFB

sync = MC_SyncToConveyorFB()
sync.ParCmd.ConveyorNo, sync.ParCmd.FrameNo = 1, 5
client.enable(sync)
client.run_until(lambda: sync.OutCmd.InSync, timeout=30.0)
# ... motions with FrameNo = 5 ...
```

### C++

```cpp
auto& sync = client.create<MC_SyncToConveyorFB>();
sync.ParCmd.ConveyorNo = 1;
sync.ParCmd.FrameNo = 5;
client.enable(sync);
client.run_until([&] { return sync.OutCmd.InSync; }, 30.0);
// ... motions with FrameNo = 5 ...
```

## See also

{{fb MC_ActivateConveyorTrackingFB}} · {{fb MC_RedefineTrackingPosFB}} · {{fb MC_ConfigureConveyorFB}}
