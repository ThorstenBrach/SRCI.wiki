## How it works

**Restarts the robot controller** (shutdown and reboot), as if it were switched off and on again.
The block has no parameters.

**When to use it:** to apply settings that only take effect after a restart – when
{{fb MC_WriteSystemVariableFB}} or {{fb MC_WriteRobotSWLimitsFB}} report `RestartRequested`, or
when the status word of the robot asks for a restart (`UserData.RestartRequested`). It is not a way to clear errors; use
{{fb MC_GroupResetFB}} for that.

**Over time:**

- The robot refuses the command while it moves. Stop the program first.
- `Done` with `OutCmd.RestartAccepted` TRUE: the robot accepted the command and is about to restart.
- Shortly afterwards the connection is lost: the {{fb MC_RobotTaskFB}} reports
  `ERR_CONNECTION_LOST`, `Initialized` and `Synchronized` fall, and all blocks of this robot end.
  When the robot is back, reset `Enable` of the RobotTask and set it again; it then connects and
  synchronizes as at the first start (see
  [When the connection is lost](Concepts-RobotTask#when-the-connection-is-lost)).
- After the restart the robot is in its last operation mode and must be enabled again
  ({{fb MC_EnableRobotFB}}).

A restart takes from several seconds to a few minutes, depending on the robot. Plan the time in the
PLC program (timeouts, messages on the HMI).

<!-- parameters -->

## Examples

<!-- st Restart -->
<!-- /st -->

### Python

```python
from srci.fb import MC_RestartControllerFB

client.execute(MC_RestartControllerFB())
client.wait_initialized(timeout=180.0)       # wait until the robot is back
```

## See also

{{fb MC_WriteSystemVariableFB}} · {{fb MC_WriteRobotSWLimitsFB}} ·
[RobotTask and initialization](Concepts-RobotTask)
