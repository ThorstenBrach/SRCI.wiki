# Operation modes

The operation mode of the robot controller decides who may move the robot and how fast. SRCI
works in the **external** modes, in which the PLC (or the Python or C++ client) is in control. The local
modes belong to the teach pendant of the robot; in them the robot reports its state, but it does
not execute the motions of the PLC.

| `OperationMode` | Value | Operated from | Speed | Enabling switch | SRCI |
|---|---|---|---|---|---|
| `T1_LOCAL` | 1 | robot panel | TCP < 250 mm/s | needed | – |
| `T2_LOCAL` | 2 | robot panel | full | needed | – |
| `AUTO` | 3 | robot panel | full | – | – |
| `AUTO_EXT` | 4 | PLC | full | – | **always supported** |
| `T1_EXT` | 5 | PLC | TCP < 250 mm/s | needed | optional |
| `T2_EXT` | 6 | PLC | full | needed | optional |

- **Automatic External** is the production mode: the robot runs the motions of the PLC at full
  speed, the cell must be closed.
- **T1 External** and **T2 External** are the manual modes for setting up, teaching and testing:
  the PLC sends the motions, but the robot moves only while a person holds the enabling switch.
  The guard door may be open in these modes (depending on the safety concept of the cell).

## Where the mode comes from

- The robot controller decides the mode – usually with a key switch or a setting on its teach
  pendant. A key switch on the robot always has priority over the PLC.
- Many robots need an extra step before the PLC may control them, e.g. choosing an "external" or
  "remote" control source on the pendant. Robots differ; see the vendor pages under
  *Robot vendors* (e.g. [JAKA](RobotSpecificInformation-Jaka): first Automatic, then the control
  source external).
- The robot starts in the mode it had before it was switched off.
- Where the robot supports it, the PLC changes the mode with [MC_SetOperationModeFB](FunctionBlocks-General-MC_SetOperationModeFB)
  (Optional profile). The block accepts only `AUTO_EXT`, `T1_EXT` and `T2_EXT`.

## Reading the mode

The current mode is reported in every telegram, independent of any command:

| Where | Type | Use |
|---|---|---|
| `UserData.OperationMode` | [OperationMode](Enumerations-OperationMode) | the value for the program and the HMI |
| `AxesGroup.State.StatusRobotArm.OperationMode` | in the status word, see [States](Concepts-States#status-word) | the same, as part of the status word |
| `UserData.StepModeExactStopActive`, `StepModeBlendingActive` | BOOL | which step mode is active |
| `UserData.ActualOverride` | REAL [%] | the override in force, which the robot may reduce in the manual modes |

A change of the mode is also written to the message buffer (`INFO_OPERATION_MODE_CHANGED`
`16#6A02`). Check the mode before you start a program: a program for Automatic External that
starts in T1 External waits for `HoldToRun` and looks like it hangs.

## Changing the mode

```mermaid
stateDiagram-v2
  direction LR
  state "T1 External" as t1
  state "T2 External" as t2
  state "Automatic External" as auto
  t1 --> auto: SetOperationMode / key switch
  auto --> t1: SetOperationMode / key switch
  t1 --> t2: SetOperationMode / key switch
  t2 --> t1: SetOperationMode / key switch
  t2 --> auto: some robots only via T1 External
  auto --> t2: some robots only via T1 External
```

- **A change switches the drives off** and interrupts the running motion. [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB)
  loses `Enabled` (it may also report `Error`). Enable the robot again; in the manual modes release
  the motions with `HoldToRun`.
- Whether buffered motions survive a change of the mode, and whether the interrupted motion can be
  continued, depends on the robot. A safe program goes back to a defined step after a change:
  [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB), then start again from a known position.
- Some robots change between `AUTO_EXT` and `T2_EXT` only via `T1_EXT`
  (`ERR_SET_OPMODE_T1EXT_REQUIRED` `16#8C08`). A mode the robot does not offer is refused
  (`ERR_OPTIONAL_PARAM_OPERATION_MODE_NOT_SUPPORTED` `16#8E12`; JAKA, for example, has no
  `T2_EXT`).
- `Done` of [MC_SetOperationModeFB](FunctionBlocks-General-MC_SetOperationModeFB) means that the robot accepted the request. Wait for
  `UserData.OperationMode` to show the new mode before you go on.

## Automatic External

The normal production mode. Buffered motions start as soon as they arrive (or after
[MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB)), at full speed scaled by the [override](Concepts-MotionParameters#speed-override).
The safety system of the cell (doors, light curtains) must be closed; opening it stops the robot
through its safety functions.

- `HoldToRun` and the enabling switch play no role.
- `ManualStep` is refused in this mode (`ERR_MANUAL_STEP_NOT_ALLOWED` `16#8C20`).
- Pauses are made with [MC_GroupInterruptFB](FunctionBlocks-BasicMove-MC_GroupInterruptFB) and [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB), aborts with
  [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB).
- Jogging ([MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB)) is possible; its `Override` then refers to the reference velocity.

## T1 External and T2 External

The manual modes for setting up, teaching and testing from the PLC:

![hold_to_run](images/figures/hold_to_run.svg)

- The robot moves only while the **enabling switch** is pressed and `HoldToRun` of
  [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB) is TRUE. Releasing either one pauses the motion; it continues when both
  are active again. The motion block shows `CommandInterrupted` meanwhile.
- `HoldToRun` needs a motion in the sequence; if there is none, the robot warns
  (`WARN_HOLD_TO_RUN_REQUIRES_MOTION_IN_SEQUENCE` `16#7C08`).
- [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB) is not allowed (`ERR_CONTINUE_NOT_POSSIBLE_BY_MANUAL_MODE` `16#8C10`);
  `HoldToRun` takes its place.
- Some robots wait for a new rising edge of `HoldToRun` for **every** buffered command, also for
  data commands in the sequence, and report the waiting command as `CommandInterrupted` instead of
  `CommandBuffered` (info `INFO_CMD_INTERRUPTED_BY_RA_STATE` `16#6F01`). Release and press
  `HoldToRun` again when a command waits.
- In **T1 External** the robot limits the TCP speed to 250 mm/s on its own, whatever rates and
  override say; it may report that it has lowered the override (`16#6A07`). T2 External allows the
  full speed – for checking a program at production speed with a person at the cell.
- Jogging ([MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB)) is the typical task here. Its `Override` then refers to the
  monitored speed of the manual mode.

### Step by step: StepMode and ManualStep

To check a program point by point, set `StepMode` of [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB). The robot then stops
after each motion and waits for a rising edge of `ManualStep`:

![cb_step_mode](images/figures/cb_step_mode.svg)

| `StepMode` | The robot stops ... | Use |
|---|---|---|
| `DEACTIVATE` | not: the motions run one after the other | normal operation |
| `EXACT_STOP` | at every target, without blending | check every taught point |
| `BLENDING` | on the blended path, where the next motion begins | check the program with its real path |

- Each rising edge of `ManualStep` releases the next motion. `HoldToRun` and the enabling switch
  must still be active.
- A waiting motion is reported as interrupted (info `INFO_CMD_INTERRUPTED_BY_RA_SEQ_STATE_DURING_STEP_MODE`
  `16#6F03`).
- `ManualStep` without `StepMode` is refused (`ERR_MANUAL_STEP_ONLY_IN_STEP_MODE_ALLOWED`
  `16#8C21`), as is `ManualStep` while the robot is not enabled (`ERR_MANUAL_STEP_WHILE_DISABLED`
  `16#8C32`).
- The robot must support at least one of the two step modes; the other may be refused
  (`16#8E16` for `EXACT_STOP`, `16#8E17` for `BLENDING`).
- `HoldToRun`, `StepMode` and `ManualStep` are parameters of the enabled block: change them while
  `EnableRobot` stays enabled, and the library sends each change to the robot.

## Example: selector switch on the machine panel

Structured Text – the operator chooses "automatic" or "set-up"; the PLC requests the mode, waits
until the robot reports it and enables the robot again. `HoldToRun` and `ManualStep` come from
buttons of the panel.

```iecst
CASE ModeStep OF
  0:  // a new choice on the selector switch?
      IF ( SelectorSetup <> LastSelectorSetup )
      THEN
        LastSelectorSetup := SelectorSetup;
        IF ( SelectorSetup )
        THEN
          OpMode.ParCmd.OperationMode := OperationMode.T1_EXT;
        ELSE
          OpMode.ParCmd.OperationMode := OperationMode.AUTO_EXT;
        END_IF
        OpMode.Execute := TRUE;
        ModeStep := 10;
      END_IF

  10: IF ( OpMode.Done )
      THEN
        OpMode.Execute := FALSE;
        ModeStep := 20;
      ELSIF ( OpMode.Error )
      THEN
        ModeError      := OpMode.ErrorID;     // e.g. 16#8C08: go via T1_EXT
        OpMode.Execute := FALSE;
        ModeStep := 0;
      END_IF

  20: // wait until the robot reports the new mode, then enable again
      IF ( AxesGroup.State.StatusRobotArm.OperationMode = OpMode.ParCmd.OperationMode )
      THEN
        EnableRobot.Enable := FALSE;          // the drives were switched off
        ModeStep := 30;
      END_IF

  30: // (acknowledge a pending error with GroupReset first, as on the EnableRobot page)
      IF ( NOT EnableRobot.Busy )
      THEN
        EnableRobot.Enable := TRUE;
        ModeStep := 0;
      END_IF
END_CASE

// manual modes: the operator's buttons go straight to the parameters of the enabled block
EnableRobot.ParCmd.HoldToRun  := ButtonHold;
EnableRobot.ParCmd.ManualStep := ButtonNextStep;
IF ( SwitchStepMode )
THEN
  EnableRobot.ParCmd.StepMode := StepMode.EXACT_STOP;
ELSE
  EnableRobot.ParCmd.StepMode := StepMode.DEACTIVATE;
END_IF
```

Python:

```python
from srci.fb import MC_EnableRobotFB, MC_GroupResetFB, MC_SetOperationModeFB
from srci.types import OperationMode, StepMode

mode = MC_SetOperationModeFB()
mode.ParCmd.OperationMode = OperationMode.T1_EXT
client.execute(mode)
client.run_until(lambda: client.program.user_data.OperationMode == OperationMode.T1_EXT,
                 timeout=5.0, what="T1 External")

client.execute(MC_GroupResetFB())               # the mode change switched the drives off
enable = MC_EnableRobotFB()
enable.ParCmd.StepMode = StepMode.EXACT_STOP
client.enable(enable)
# ... start motions with client.start(...), then:
enable.ParCmd.HoldToRun = True                  # the robot moves while the enabling switch is pressed
enable.ParCmd.ManualStep = True                 # rising edge: next motion
```

C++:

```cpp
MC_SetOperationModeFB mode;
mode.ParCmd.OperationMode = OperationMode::T1_EXT;
client.execute(mode);
client.run_until([&] { return client.program().user_data.OperationMode == OperationMode::T1_EXT; }, 5.0);

client.execute<MC_GroupResetFB>();              // the mode change switched the drives off
auto& enable = client.create<MC_EnableRobotFB>();
enable.ParCmd.StepMode = StepMode::EXACT_STOP;
client.enable(enable);
// ... start motions with client.start(...), then:
client.call([&] {
    enable.ParCmd.HoldToRun = true;             // the robot moves while the enabling switch is pressed
    enable.ParCmd.ManualStep = true;            // rising edge: next motion
});
```

## Typical mistakes

| Symptom | Cause | Remedy |
|---|---|---|
| Motions stay `CommandBuffered` or `CommandInterrupted`, nothing moves | manual mode, `HoldToRun` FALSE or enabling switch released | check `UserData.OperationMode`; press both |
| Each command waits for `HoldToRun` | the robot wants a new edge per command | release and press `HoldToRun` again |
| GroupContinue fails with `16#8C10` | manual mode | use `HoldToRun` instead |
| After a mode change nothing works | the drives are off | enable the robot again |
| The robot moves slower than programmed | T1 limits the TCP to 250 mm/s; the override was lowered | expected in T1; check `UserData.ActualOverride` |
| SetOperationMode fails with `16#8C08` | the robot needs T1 External between `AUTO_EXT` and `T2_EXT` | change in two steps |
| SetOperationMode has no effect | key switch or pendant setting has priority | set the robot to external control |

> [!WARNING]
> The operation modes are part of the safety concept of the robot. SRCI only reports and requests
> them; the safety functions (reduced speed, enabling switch, guard doors) are provided by the safety
> system of the robot and the cell. Never build a safety function on `HoldToRun`, on the mode
> reported in the telegram or on any other SRCI signal.
