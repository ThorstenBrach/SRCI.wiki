## How it works

Writes the **configuration of a conveyor** `ConveyorNo` to the robot controller.

- `ConveyorOrigin`: origin of the conveyor (X axis in the direction of flow; for a circular conveyor
  the centre). `ConveyorType`: linear or circular (`Radius`).
- Zones along the conveyor [mm]: `StartDistance` (origin → start of the sync-in zone), `SyncInLength`
  (the robot speeds up to the conveyor), then the zone in which it follows, `SyncOutLength` and
  `EndDistance` (end of the sync-out zone). The robot warns when the part enters the sync-out zone and
  stops when it leaves it.

Conveyor tracking works in four steps: {{fb MC_ConfigureConveyorFB}} (or configuration on the robot)
→ {{fb MC_ActivateConveyorTrackingFB}} (stays enabled) → {{fb MC_RedefineTrackingPosFB}} when a part
is detected → {{fb MC_SyncToConveyorFB}} to follow the part; motions in the tracking frame are then
relative to the moving part.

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

## See also

{{fb MC_ActivateConveyorTrackingFB}}
