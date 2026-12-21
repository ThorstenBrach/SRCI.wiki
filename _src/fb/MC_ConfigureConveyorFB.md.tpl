## How it works

Writes the **configuration of conveyor** `ConveyorNo` to the robot controller: where the belt is,
whether it is straight or round, and where along the belt the robot may catch up with a part and
must let it go. The robot does not move. Many robots can also be configured on the robot
controller itself; then this block is not needed.

{{figure calc_conveyor_tracking}}

- `ConveyorOrigin` (frame data, relative to `ConveyorOrigin.ReferenceFrame`): the origin of the
  belt. Its **X axis points in the direction of flow**. For a circular conveyor
  (`ConveyorType` = `CIRCULAR_CONVEYOR_TRACKING`) the origin is the centre and `Radius` [mm] the
  radius.
- The zones are measured along the belt from the origin [mm]:
  - `StartDistance`: origin → start of the **sync-in zone**. Before it the robot does not start to
    synchronize (with `SyncInMode` `IN_SYNC_IN_ZONE` of {{fb MC_SyncToConveyorFB}}).
  - `SyncInLength`: length of the sync-in zone, in which the robot catches up with the part.
  - `SyncOutLength`: length of the **sync-out zone** before the end.
  - `EndDistance`: origin → end of the sync-out zone, the end of the range in which the robot
    follows a part.
- Between the sync-in and the sync-out zone the robot works on the part.
  `OutCmd.TrackingStatus` of {{fb MC_ActivateConveyorTrackingFB}} reports when the part enters
  (`SyncOutZoneEntered`) and leaves (`SyncOutZoneLeft`) the sync-out zone; how the robot reacts there
  is decided by the robot controller – see the robot documentation.

When to use it: once at start-up, or when the conveyor or the zones change. Configure before
{{fb MC_ActivateConveyorTrackingFB}} is enabled.

Behaviour: an Execute block outside the sequence; it ends with `Done` when the robot controller has
taken the configuration (see [Function block behavior](Concepts-FunctionBlockBehavior)).

Points to watch:

- Measure `ConveyorOrigin` like a user frame, e.g. with {{fb MC_CalculateFrameFB}} (origin on the
  belt, the X point downstream).
- Choose the zones so that the robot can reach the part in the whole range from `StartDistance` to
  `EndDistance`, and so that `StartDistance` + `SyncInLength` < `EndDistance` − `SyncOutLength`.
- The robot must be able to reach the belt speed within `SyncInLength`.

<!-- parameters -->

## Examples

<!-- st Conv -->
Conv.ParCmd.ConveyorNo := 1;
Conv.ParCmd.ConveyorOrigin := ConveyorFrame;
Conv.ParCmd.StartDistance := 200.0;
Conv.ParCmd.SyncInLength := 100.0;
Conv.ParCmd.SyncOutLength := 100.0;
Conv.ParCmd.EndDistance := 1500.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_ConfigureConveyorFB

cfg = MC_ConfigureConveyorFB()
cfg.ParCmd.ConveyorNo = 1
cfg.ParCmd.StartDistance, cfg.ParCmd.SyncInLength = 200.0, 100.0
cfg.ParCmd.SyncOutLength, cfg.ParCmd.EndDistance = 100.0, 1500.0
client.execute(cfg)
```

### C++

```cpp
MC_ConfigureConveyorFB cfg;
cfg.ParCmd.ConveyorNo = 1;
cfg.ParCmd.StartDistance = 200.0F;
cfg.ParCmd.SyncInLength = 100.0F;
cfg.ParCmd.SyncOutLength = 100.0F;
cfg.ParCmd.EndDistance = 1500.0F;
client.execute(cfg);
```

## See also

{{fb MC_ActivateConveyorTrackingFB}} · {{fb MC_SyncToConveyorFB}} · {{fb MC_CalculateFrameFB}}
