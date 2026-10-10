## How it works

EnableRobot switches the drives of the robot on (`Enable` TRUE) and off (`Enable` FALSE). Only
an enabled robot executes motions; read and write commands work without it.

- `Enabled` is TRUE while the robot is enabled.
- If the drives are switched off by an error, by the safety system or by a change of the operation
  mode, `Enabled` falls and the block reports the error. Acknowledge with
  {{fb MC_GroupResetFB}}, then reset `Enable` and set it again.
- Many robot controllers refuse to enable while an error is pending – run GroupReset first.
- In the manual operation modes *T1 External* / *T2 External* the enabling switch must be pressed
  before the robot can be enabled.

**HoldToRun, StepMode, ManualStep** control in which way buffered motions are released:

| Parameter | Effect |
|---|---|
| `HoldToRun` | buffered motions run only while it is TRUE; FALSE interrupts, TRUE again continues. Needed in T1/T2 External. |
| `StepMode` | `DEACTIVATE`: motions run one after the other. `BLENDING` / `EXACT_STOP`: the robot stops after each motion (at the start of the blending zone / at the target) and waits for `ManualStep`. |
| `ManualStep` | rising edge: start the next motion in step mode (manual operation modes only). |

In the automatic operation mode the robot starts buffered motions immediately (`StepMode`
`DEACTIVATE`), or after `HoldToRun` / {{fb MC_GroupContinueFB}}.

<!-- parameters -->

## Examples

### Structured Text

```iecst
GroupReset(Execute := StartUp AND NOT GroupReset.Done, AxesGroup := AxesGroup);

EnableRobot(Enable    := StartUp AND GroupReset.Done,
            AxesGroup := AxesGroup);

RobotReady := EnableRobot.Enabled;
```

### Python

```python
from srci.fb import MC_EnableRobotFB, MC_GroupResetFB

client.execute(MC_GroupResetFB())          # acknowledge what is pending
enable = client.enable(MC_EnableRobotFB()) # returns when Enabled (raises on Error)
# ... motions ...
client.disable(enable)                     # drives off
```

## See also

[States](Concepts-States) · {{fb MC_GroupResetFB}} · {{fb MC_SetOperationModeFB}}
