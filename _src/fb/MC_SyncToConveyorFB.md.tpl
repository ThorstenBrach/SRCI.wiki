## How it works

**Synchronizes the robot with the part** in tracking frame `FrameNo` (the frame of
{{fb MC_RedefineTrackingPosFB}}). While synchronous (`OutCmd.InSync`), motions in this frame are
relative to the moving part.

- `SyncInMode`: start in the sync-in zone (default), after a distance or time (`SyncInParameter`
  [mm or ms]) or at once.
- `MaxVelocity` / `MaxAcceleration` limit the catching-up (0 = limits of the robot); the speed must be
  above the conveyor speed.
- Synchronization ends when a motion uses another frame, when the frame is written, or when the part
  leaves the sync-out zone.

Conveyor tracking works in four steps: {{fb MC_ConfigureConveyorFB}} (or configuration on the robot)
→ {{fb MC_ActivateConveyorTrackingFB}} (stays enabled) → {{fb MC_RedefineTrackingPosFB}} when a part
is detected → {{fb MC_SyncToConveyorFB}} to follow the part; motions in the tracking frame are then
relative to the moving part.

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

## See also

{{fb MC_ActivateConveyorTrackingFB}} · {{fb MC_RedefineTrackingPosFB}}
