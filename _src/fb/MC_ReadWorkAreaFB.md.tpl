## How it works

**Reads the definition of work area `WorkAreaNo` from the robot** into `OutCmd.WorkAreaData`
(`OutCmd.WorkAreaNoReturn` repeats the number). The robot does not move and the monitoring is not
changed. Use it to check what is stored on the robot – e.g. after a work area was taught or changed
on the teach pendant – or to copy a definition, change it and write it back with
{{fb MC_WriteWorkAreaFB}}.

- A work area (`RobotWorkAreaData`) is a box, cylinder or sphere in a frame, or limits of the axes
  (`AreaType`). `AreaMode` FALSE = the robot must stay inside, TRUE = it must stay outside.
  `ReactionMode`: no reaction, abort or interrupt the motion. The fields are explained on
  {{fb MC_WriteWorkAreaFB}}.
- Whether the area is active is not part of the definition – read it with
  {{fb MC_MonitorWorkAreaFB}} (`OutCmd.ActivationState`).
- With `UpdateSystemData` = TRUE (default) the result is also stored in the `WorkAreas` array that
  is connected to the {{fb MC_RobotTaskFB}} (Python: `client.program.work_areas`, C++: `client.program().work_areas`), so that the PLC
  copy matches the robot.
- `WorkAreaNo` must not be higher than the highest work area number the robot reports; otherwise the
  block reports an error.
- Work areas are **not a safety function**.

The block runs in the parallel buffer and needs no motion or power.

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
print(area.AreaType.name, area.X.LowerLimit, area.X.UpperLimit)
```

### C++

```cpp
MC_ReadWorkAreaFB rd;
rd.ParCmd.WorkAreaNo = 1;
const auto& area = client.execute(rd).OutCmd.WorkAreaData;
std::printf("type %d, X %.1f ... %.1f\n", int(area.AreaType), area.X.LowerLimit, area.X.UpperLimit);
```

## See also

{{fb MC_WriteWorkAreaFB}} · {{fb MC_ActivateWorkAreaFB}} · {{fb MC_MonitorWorkAreaFB}}
