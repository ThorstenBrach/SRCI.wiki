# Operation modes

The operation mode of the robot controller decides who may move the robot and how fast. SRCI
works in the **external** modes, in which the PLC (or the Python client) is in control.

| ID | Mode | Operated from | Speed | Enabling switch | SRCI |
|---|---|---|---|---|---|
| 1 | T1 | robot panel | TCP < 250 mm/s | needed | – |
| 2 | T2 | robot panel | full | needed | – |
| 3 | Automatic | robot panel | full | – | – |
| 4 | **Automatic External** | PLC | full | – | **always supported** |
| 5 | **T1 External** | PLC | TCP < 250 mm/s | needed | optional |
| 6 | **T2 External** | PLC | full | needed | optional |
| 0 | – | – | – | – | configuration error |

- The current mode is reported in every telegram: status word of the robot arm, see
  [RaStatusWord](Structures-RaStatusWord), and `UserData.OperationMode`.
- The robot starts in the mode it had before it was switched off. A key switch on the robot
  controller always has priority.
- Where the robot supports it, the mode is changed from the PLC with
  [MC_SetOperationModeFB](FunctionBlocks-General-MC_SetOperationModeFB) (Optional profile).
- A change of the mode switches the drives off and interrupts the running motion; enable the robot
  again ([MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB)).

## Automatic External

The normal production mode. Buffered motions start as soon as they arrive (or after
[MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB)), at full speed scaled by the override. The safety system of the cell
(doors, light curtains) must be closed.

## T1 External and T2 External

The manual modes for setting up, teaching and testing from the PLC:

![hold_to_run](images/figures/hold_to_run.svg)

- The robot moves only while the **enabling switch** is pressed and `HoldToRun` of
  [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB) is TRUE. Releasing either one pauses the motion; it continues when both
  are active again.
- [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB) is not allowed (`16#8C10`); `HoldToRun` takes its place.
- Some robots wait for a new rising edge of `HoldToRun` for **every** buffered command, also for
  data commands in the sequence, and report the waiting command as `CommandInterrupted` instead of
  `CommandBuffered`. Release and press `HoldToRun` again when a command waits.
- With `StepMode` the robot stops after each motion and waits for a rising edge of `ManualStep` –
  useful for checking a program point by point.
- In T1 External the robot limits the TCP speed to 250 mm/s on its own, whatever rates and override
  say. Jogging ([MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB)) is the typical task here.

```mermaid
stateDiagram-v2
  direction LR
  state "T1 / T2 External" as man
  state "Automatic External" as auto
  man --> man: HoldToRun and enabling switch
  man --> auto: mode change, drives off
  auto --> man: mode change, drives off
```

> [!WARNING]
> The operation modes are part of the safety concept of the robot. SRCI only reports and requests
> them; the safety functions (reduced speed, enabling switch, guard doors) are provided by the safety
> system of the robot and the cell.
