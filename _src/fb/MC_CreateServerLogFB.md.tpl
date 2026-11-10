## How it works

Makes the robot controller store a **server log**: a snapshot of its event log, its system states
and the content of its command register at this moment. `OutCmd.ServerLogID` returns the ID of the
new log; read it with {{fb MC_ReadServerLogFB}}.

- Use it right after something went wrong (an error, an unexpected stop): the log then shows what
  the robot controller saw just before. Combined with a trigger (`ListenerID` > 0) the log is
  created exactly at the moment of the event, without the delay of the PLC.
- The robot controller keeps a limited number of logs. When there is no room left, it overwrites
  the oldest one and reports an info.
- The command runs in the parallel buffer: it works while motions are running and without power.

<!-- parameters -->

## Examples

<!-- st CreateLog -->
<!-- done -->
LastLogID := CreateLog.OutCmd.ServerLogID;
<!-- /st -->

### Python

```python
from srci.fb import MC_CreateServerLogFB

log_id = client.execute(MC_CreateServerLogFB()).OutCmd.ServerLogID
```

## See also

{{fb MC_ReadServerLogFB}} · {{fb MC_ReadMessagesFB}} · [Diagnostics](Concepts-Diagnostics)
