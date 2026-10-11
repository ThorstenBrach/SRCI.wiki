## How it works

Reads the definition of work area `WorkAreaNo` into `OutCmd.WorkAreaData`.

- A work area (`RobotWorkAreaData`) is a box, cylinder or sphere in a frame, or limits of the axes
  (`AreaType`). `AreaMode` FALSE = the robot must stay inside, TRUE = it must stay outside.
  `ReactionMode`: no reaction, abort or interrupt the motion.
- Work areas are **not a safety function**.
- With `UpdateSystemData` = TRUE (default) it is also stored in the `WorkAreas` array of the
  {{fb MC_RobotTaskFB}} (Python: `client.program.work_areas`).

<!-- parameters -->

## Examples

<!-- st ReadArea -->
ReadArea.ParCmd.WorkAreaNo := 1;
<!-- done -->
Area := ReadArea.OutCmd.WorkAreaData;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadWorkAreaFB

rd = MC_ReadWorkAreaFB()
rd.ParCmd.WorkAreaNo = 1
area = client.execute(rd).OutCmd.WorkAreaData
print(area.AreaType.name, area.XLowerLimit, area.XUpperLimit)
```

## See also

{{fb MC_WriteWorkAreaFB}} · {{fb MC_ActivateWorkAreaFB}} · {{fb MC_MonitorWorkAreaFB}}
