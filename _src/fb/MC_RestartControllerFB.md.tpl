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
- Shortly afterwards the connection is lost: `Initialized` and `Synchronized` of the
  {{fb MC_RobotTaskFB}} fall, and all blocks of this robot end. Which error the RobotTask reports
  depends on how the robot goes down: usually the LifeSign timeout `ERR_LIFESIGN_TIMEOUT_0x80A5`
  (`16#80A5`), because the robot's LifeSign stops; if the robot first resets the interface,
  `16#80A7` or one of its own codes `16#A1` … `16#AD`.
  When the robot is back, reset `Enable` of the RobotTask and set it again; it then connects and
  synchronizes as at the first start (see
  [When the connection is lost](Concepts-RobotTask#when-the-connection-is-lost)).
- After the restart the robot is in its last operation mode and must be enabled again
  ({{fb MC_EnableRobotFB}}).

{{figure fa_restart_controller}}

The chart shows the usual case: `Done` first, then the robot's LifeSign stops and the RobotTask
reports the timeout. When the robot is back, a new rising edge of `Enable` starts the connection
again.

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

### C++

```cpp
client.execute<MC_RestartControllerFB>();
client.wait_initialized(180.0);             // wait until the robot is back
```

## See also

{{fb MC_WriteSystemVariableFB}} · {{fb MC_WriteRobotSWLimitsFB}} ·
[RobotTask and initialization](Concepts-RobotTask)
