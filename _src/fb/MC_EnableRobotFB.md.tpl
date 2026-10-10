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

The blocks are called at one central place in every cycle (see
[RobotTask and initialization](Concepts-RobotTask#rules-for-the-plc-program)); the program only sets
`Execute` / `Enable` and evaluates the outputs.

```iecst
VAR_GLOBAL
  AxesGroup   : AxesGroup;
  GroupReset  : MC_GroupResetFB;
  EnableRobot : MC_EnableRobotFB;
END_VAR

// central call of all blocks of this robot, in every cycle, before the RobotTask
GroupReset (AxesGroup := AxesGroup);
EnableRobot(AxesGroup := AxesGroup);
```

```iecst
CASE Step OF
  10: // acknowledge pending errors first
      IF (( NOT GroupReset.Busy  ) AND
          ( NOT GroupReset.Error ))
      THEN
        GroupReset.Execute := TRUE;
        Step := 20;
      END_IF

  20: IF ( GroupReset.Done )
      THEN
        GroupReset.Execute := FALSE;
        Step := 30;
      ELSIF ( GroupReset.Error )
      THEN
        GroupReset.Execute := FALSE;
        Step := 900;                  // error handling, see GroupReset.ErrorID
      END_IF

  30: // switch the drives on
      IF (( NOT EnableRobot.Busy  ) AND
          ( NOT EnableRobot.Error ))
      THEN
        EnableRobot.Enable := TRUE;
        Step := 40;
      END_IF

  40: IF ( EnableRobot.Enabled )
      THEN
        Step := 100;                  // robot ready: start the program
      ELSIF ( EnableRobot.Error )
      THEN
        EnableRobot.Enable := FALSE;
        Step := 900;                  // error handling, see EnableRobot.ErrorID
      END_IF
END_CASE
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
