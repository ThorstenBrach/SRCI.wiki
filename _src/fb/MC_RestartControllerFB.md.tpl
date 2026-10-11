## How it works

**Restarts the robot controller** (shutdown and reboot).

- Refused while the robot moves.
- `OutCmd.RestartAccepted` TRUE: the robot accepted the command and is about to restart. The connection
  is lost (interface not initialized); the {{fb MC_RobotTaskFB}} connects and synchronizes again when
  the robot is back.
- After the restart the robot is in its last operation mode and must be enabled again
  ({{fb MC_EnableRobotFB}}).
- Typical use: apply settings that need a restart (`RestartRequested` of
  {{fb MC_WriteSystemVariableFB}} or {{fb MC_WriteRobotSWLimitsFB}}).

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

{{fb MC_WriteSystemVariableFB}} · [RobotTask and initialization](Concepts-RobotTask)
