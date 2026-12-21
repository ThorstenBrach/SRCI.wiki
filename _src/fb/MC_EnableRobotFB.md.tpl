## How it works

EnableRobot switches the drives of the robot on (`Enable` TRUE) and off (`Enable` FALSE). Only an
enabled robot executes motions; read and write commands work without it. The block stays active
as long as `Enable` is TRUE, and it is also the place where the PLC releases motions in the manual
modes: `HoldToRun`, `StepMode` and `ManualStep` are sent with the command and every change of them
while the block is enabled is passed on to the robot (`ParameterAccepted` confirms it).

It is an *enable* block (see [Function block behavior](Concepts-FunctionBlockBehavior#enable-behavior)):

- `Busy` is TRUE from the rising edge of `Enable` until the robot reports the requested state, and
  again after the falling edge until the robot confirms that the drives are off.
- `Enabled` is TRUE while the drives are on. If they are switched off by an error, by the safety
  system or by a change of the operation mode, `Enabled` falls; on an error the block also reports
  `Error`. Remove the cause, acknowledge with {{fb MC_GroupResetFB}}, then reset `Enable` and set
  it again.
- Many robot controllers refuse to enable while an error is pending – run GroupReset first.
- If a synchronization is configured for the time after the start-up
  (`SynchronizationModes[AFTER_START_UP]`), the block is accepted only when the
  {{fb MC_RobotTaskFB}} reports `Synchronized`; otherwise it ends with
  `ERR_SYNC_STATE_PROHIBITS_COMMAND`. Wait for `Synchronized` before you set `Enable`.

**Releasing motions.** In *Automatic External* the robot starts buffered motions as soon as they
arrive (with `StepMode` *DEACTIVATE*). In *T1 External* / *T2 External* the enabling switch must be
pressed and:

| Parameter | Effect |
|---|---|
| `HoldToRun` | buffered motions run only while it is TRUE. FALSE pauses the motion on its path (it is interrupted, not aborted); TRUE again continues it. |
| `StepMode` | `DEACTIVATE`: the motions run one after the other. `BLENDING`: the robot follows the blended path and stops where the next segment begins. `EXACT_STOP`: the robot moves to each target without blending and stops there. |
| `ManualStep` | a rising edge releases the next motion while the robot waits in step mode. |

{{figure gen_enable_robot}}

Some robots wait for a new rising edge of `HoldToRun` for every buffered command; the vendor pages
under *Robot vendors* list what is known. See also [Operation modes](Concepts-OperationModes).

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

Manual mode with step mode: the operator's buttons go straight to the parameters of the enabled
block.

```iecst
EnableRobot.ParCmd.StepMode   := StepMode.EXACT_STOP;   // stop at every target
EnableRobot.ParCmd.HoldToRun  := ButtonHold;            // the robot moves only while pressed
EnableRobot.ParCmd.ManualStep := ButtonNextStep;        // rising edge: next motion
```

### Python

```python
from srci.fb import MC_EnableRobotFB, MC_GroupResetFB
from srci.types import StepMode

client.execute(MC_GroupResetFB())          # acknowledge what is pending
enable = client.enable(MC_EnableRobotFB()) # returns when Enabled (raises on Error)
# ... motions ...
client.disable(enable)                     # drives off

# T1 External: release the buffered motions one by one
enable = MC_EnableRobotFB()
enable.ParCmd.StepMode = StepMode.EXACT_STOP
client.enable(enable)
enable.ParCmd.HoldToRun = True             # sent to the robot as a parameter update
enable.ParCmd.ManualStep = True            # rising edge: next motion
```

### C++

```cpp
client.execute<MC_GroupResetFB>();                      // acknowledge what is pending
auto& enable = client.create<MC_EnableRobotFB>();
client.enable(enable);                                  // returns when Enabled (throws on Error)
// ... motions ...
client.disable(enable);                                 // drives off

// T1 External: release the buffered motions one by one
enable.ParCmd.StepMode = StepMode::EXACT_STOP;
client.enable(enable);
client.call([&] { enable.ParCmd.HoldToRun = true; });   // sent to the robot as a parameter update
client.call([&] { enable.ParCmd.ManualStep = true; });  // rising edge: next motion
```

## See also

[States](Concepts-States) · [Operation modes](Concepts-OperationModes) · {{fb MC_GroupResetFB}} ·
{{fb MC_SetOperationModeFB}} · {{fb MC_GroupContinueFB}}
