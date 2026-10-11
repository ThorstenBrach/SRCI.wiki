## How it works

Switches the **collision detection** of the robot on (`ActivateMonitoring` = TRUE) or off. On a
collision the robot stops, reports an error and sets `CollisionDetected` in the status; after
acknowledging, the motion can be continued.

- `ReactionMode`: stand still, or move back along the path (`REVERSED_MOVEMENT`).
- Thresholds: automatic, or manual per axis (`LimitAxis` in %, Nm or mA). `Sensitivity` /
  `SensitivityAxis` [%]: 100 = vendor default, more = more sensitive (0 … 200). **Set them** – the
  start value 0 is the lowest sensitivity.
- With `ProcessingMode` buffered (in the sequence) the detection is switched at an exact point of the
  program, e.g. off before pressing a part into a fixture and on again afterwards.
- Not possible together with an active force control, force limit, hard-stop search, soft switch,
  or free drive.

<!-- parameters -->

## Examples

<!-- st Coll -->
Coll.ParCmd.ActivateMonitoring := TRUE;
Coll.ParCmd.Sensitivity := 100.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_CollisionDetectionFB

coll = MC_CollisionDetectionFB()
coll.ParCmd.ActivateMonitoring = True
coll.ParCmd.Sensitivity = 100.0
client.execute(coll)
```

## See also

[Diagnostics](Concepts-Diagnostics) · {{fb MC_ForceLimitFB}}
