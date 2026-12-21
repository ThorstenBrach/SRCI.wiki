## How it works

**Switches the monitoring of work area `WorkAreaNo` on (`ActivateArea` = TRUE) or off (FALSE).**
From the activation on, the robot controller watches the area and reacts as written in its
definition: `AreaMode` decides whether the robot must stay inside or outside, `ReactionMode` whether
a violation is only reported, aborts the motion or interrupts it (see the animation on
{{fb MC_WriteWorkAreaFB}}).

Typical use: activate a "do not enter" box over a loading station while an operator works there,
and deactivate it when the station is free again; or activate a stay-inside area while a new program
is tried out.

{{figure fa_work_area_activation}}

The same motion twice: before the activation the robot crosses the area; after `Done` the robot
controller watches it and reacts as defined in the area (here `ABORT`).

- Write the definition first with {{fb MC_WriteWorkAreaFB}}. An active area can only be overwritten
  if its `ActiveModification` is TRUE – otherwise deactivate it, write it, activate it again.
- The block reports `Done` when the robot has switched the monitoring. It runs in the parallel
  buffer, i.e. at once and not at a place in the sequence.
- To see whether an area is active and whether it is violated, use {{fb MC_MonitorWorkAreaFB}}.
- `WorkAreaNo` must not be higher than the highest work area number the robot reports; otherwise the
  block reports an error.
- Work areas are **not a safety function**.

<!-- parameters -->

## Examples

<!-- st Act -->
Act.ParCmd.WorkAreaNo := 1;
Act.ParCmd.ActivateArea := TRUE;       // FALSE: deactivate
<!-- /st -->

### Python

```python
from srci.fb import MC_ActivateWorkAreaFB

act = MC_ActivateWorkAreaFB()
act.ParCmd.WorkAreaNo, act.ParCmd.ActivateArea = 1, True
client.execute(act)
```

### C++

```cpp
MC_ActivateWorkAreaFB act;
act.ParCmd.WorkAreaNo = 1;
act.ParCmd.ActivateArea = true;
client.execute(act);
```

## See also

{{fb MC_WriteWorkAreaFB}} · {{fb MC_MonitorWorkAreaFB}} · {{fb MC_ReadWorkAreaFB}}
