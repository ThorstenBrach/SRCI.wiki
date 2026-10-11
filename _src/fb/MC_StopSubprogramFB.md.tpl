## How it works

Stops subprograms started with {{fb MC_CallSubprogramFB}}:

| `StopMode` | `TargetID` |
|---|---|
| `STOP_JOB_ID` (default) | the `JobID` – all runs of this program |
| `STOP_INSTANCE_ID` | the `InstanceID` of one run (`OutCmd.InstanceID` of CallSubprogram) |
| `STOP_ALL_SUBPROGRAMS` | -1 |

- A motion of the subprogram stops on its path; the CallSubprogram block reports `CommandAborted`.
- `ProcessingMode`: at once (`PARALLEL`, default), in the sequence, or as a trigger action.

<!-- parameters -->

## Examples

<!-- st StopSub -->
StopSub.ParCmd.StopMode := StopMode.STOP_JOB_ID;
StopSub.ParCmd.TargetID := 12;
<!-- /st -->

### Python

```python
from srci.fb import MC_StopSubprogramFB
from srci.types import StopMode

stop = MC_StopSubprogramFB()
stop.ParCmd.StopMode, stop.ParCmd.TargetID = StopMode.STOP_JOB_ID, 12
client.execute(stop)
```

## See also

{{fb MC_CallSubprogramFB}}
