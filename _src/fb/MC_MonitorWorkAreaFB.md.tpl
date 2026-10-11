## How it works

Reports continuously whether work area `WorkAreaNo` is **active** (`OutCmd.ActivationState`) and
whether it is **violated** (`OutCmd.MonitoringState`), while `Enable` is TRUE and `Valid` is
reported.

- Switching the block off only stops the reports; the work area itself stays active.

<!-- parameters -->

## Examples

<!-- st Mon -->
Mon.ParCmd.WorkAreaNo := 1;
<!-- done -->
AreaViolated := ( Mon.OutCmd.MonitoringState <> 0 );
<!-- /st -->

### Python

```python
from srci.fb import MC_MonitorWorkAreaFB

mon = MC_MonitorWorkAreaFB()
mon.ParCmd.WorkAreaNo = 1
client.enable(mon)
print("violated" if mon.OutCmd.MonitoringState else "ok")
```

## See also

{{fb MC_ActivateWorkAreaFB}} · {{fb MC_WriteWorkAreaFB}}
