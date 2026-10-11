## How it works

Writes the **software limits** of the joints J1 … J6 and E1 … E6 (`LimitValues`, lower and upper limit
per axis in ° or mm), or restores the factory values with `ResetToFactoryDefaults` = TRUE.

- The robot refuses limits outside the mechanical range.
- `OutCmd.RestartRequested` TRUE: the new limits apply only after a restart of the robot controller
  ({{fb MC_RestartControllerFB}}); until then {{fb MC_ReadRobotSWLimitsFB}} returns the old values.
- Read the current limits first and change only what you need.

<!-- parameters -->

## Examples

<!-- st Limits -->
Limits.ParCmd.LimitValues := NewLimits;
<!-- done -->
RestartNeeded := Limits.OutCmd.RestartRequested;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadRobotSWLimitsFB, MC_WriteRobotSWLimitsFB

limits = client.execute(MC_ReadRobotSWLimitsFB()).OutCmd.LimitValues
limits.J1UpperLimit = 120.0
wr = MC_WriteRobotSWLimitsFB()
wr.ParCmd.LimitValues = limits
if client.execute(wr).OutCmd.RestartRequested:
    print("restart the robot controller to apply")
```

## See also

{{fb MC_ReadRobotSWLimitsFB}} · {{fb MC_RestartControllerFB}}
