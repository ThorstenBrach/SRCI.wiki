## How it works

**Activates** (`ActivateArea` = TRUE) or deactivates (FALSE) the work area `WorkAreaNo`. From then on
the robot reacts as defined in the work area when it leaves or enters it.

<!-- parameters -->

## Examples

<!-- st Act -->
Act.ParCmd.WorkAreaNo := 1;
Act.ParCmd.ActivateArea := TRUE;
<!-- /st -->

### Python

```python
from srci.fb import MC_ActivateWorkAreaFB

act = MC_ActivateWorkAreaFB()
act.ParCmd.WorkAreaNo, act.ParCmd.ActivateArea = 1, True
client.execute(act)
```

## See also

{{fb MC_WriteWorkAreaFB}} · {{fb MC_MonitorWorkAreaFB}}
