## How it works

Makes the robot controller store a **server log**: a snapshot of its event log, its system states
and the content of its command register at this moment. `OutCmd.ServerLogID` returns the ID of the
new log; read it with {{fb MC_ReadServerLogFB}}. The robot does not move and nothing else changes.

{{figure fa_server_log}}

The animation shows both steps: CreateServerLog stores the snapshot as a new log on the robot
controller (here it overwrites the oldest one), ReadServerLog then fetches it line by line.

**When to use it:** right after something went wrong (an error, an unexpected stop), so that the
log shows what the robot controller saw just before. For the messages that are pending now,
{{fb MC_ReadMessagesFB}} or `AxesGroup.MessageLog` is enough; a server log is the detailed record
for later analysis or for the robot vendor's support.

**Where the command runs** (`ProcessingMode`, `SequenceFlag`):

- *PARALLEL* (default, with `NO_SEQUENCE`): at once, also while motions are running and with the
  drives off.
- *BUFFERED* / *ABORTING* with `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE`: in the sequence, after the
  motions before it – the log then shows the state at that point of the program.
- *TRIGGER_ONCE* / *TRIGGER_MULTIPLE* with `ListenerID` > 0: when a trigger fires, for example a
  trigger on an error ({{fb MC_SetTriggerErrorFB}}). The log is then taken exactly at the moment
  of the event, without the delay of the PLC. `OutCmd.InvocationCounter` counts the logs created
  this way. See [Triggers](Concepts-Triggers).
- Continuous modes are not offered; the block refuses them.

The robot controller keeps a limited number of logs. When there is no room left, it overwrites the
oldest one and reports an info. Server logs belong to the Core profile, so the library always sends
the command; some robots still do not support them and answer with an error (see the vendor pages).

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

### C++

```cpp
MC_CreateServerLogFB create;
const auto log_id = client.execute(create).OutCmd.ServerLogID;
```

## See also

{{fb MC_ReadServerLogFB}} · {{fb MC_ReadMessagesFB}} · [Diagnostics](Concepts-Diagnostics)
