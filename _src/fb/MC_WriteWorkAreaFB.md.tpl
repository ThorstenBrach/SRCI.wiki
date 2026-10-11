## How it works

Writes the definition of work area `WorkAreaNo` (`ParCmd.WorkAreaData`). Activate it afterwards with
{{fb MC_ActivateWorkAreaFB}}.

- A work area (`RobotWorkAreaData`) is a box, cylinder or sphere in a frame, or limits of the axes
  (`AreaType`). `AreaMode` FALSE = the robot must stay inside, TRUE = it must stay outside.
  `ReactionMode`: no reaction, abort or interrupt the motion.
- Work areas are **not a safety function**.
- Only the fields of the chosen `AreaType` are used. Work areas may overlap.

<!-- parameters -->

## Examples

<!-- st WriteArea -->
WriteArea.ParCmd.WorkAreaNo := 1;
WriteArea.ParCmd.WorkAreaData := TableArea;
<!-- /st -->

### Python

```python
from srci.fb import MC_WriteWorkAreaFB
from srci.types import AreaType

wr = MC_WriteWorkAreaFB()
wr.ParCmd.WorkAreaNo = 1
a = wr.ParCmd.WorkAreaData
a.AreaType = AreaType.BOX
a.XLowerLimit, a.XUpperLimit = 200.0, 800.0
a.YLowerLimit, a.YUpperLimit = -400.0, 400.0
a.ZLowerLimit, a.ZUpperLimit = 0.0, 600.0
client.execute(wr)
```

## See also

{{fb MC_ActivateWorkAreaFB}} · {{fb MC_ReadWorkAreaFB}}
