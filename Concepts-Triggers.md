# Triggers

A trigger lets the robot controller start a command **at the right moment by itself** – exactly
at a point of the path, when an input changes or when a force limit is reached – without the
delay of a round trip to the PLC.

## Action and trigger function

| | Action | Trigger function |
|---|---|---|
| What | an ordinary command that waits to be triggered, e.g. [MC_WriteDigitalOutputsFB](FunctionBlocks-Write-MC_WriteDigitalOutputsFB) | a command that watches a condition |
| ID | `ListenerID` > 0 | `EmitterID` > 0 |
| Examples | write outputs, read inputs or positions, start a measurement | [MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB) (path distance, velocity, time), [MC_SetTriggerRegisterFB](FunctionBlocks-Trigger-MC_SetTriggerRegisterFB) (I/O, registers), [MC_SetTriggerLimitFB](FunctionBlocks-Trigger-MC_SetTriggerLimitFB) (current, force, temperature), [MC_SetTriggerUserFB](FunctionBlocks-Trigger-MC_SetTriggerUserFB) (signal from the PLC), [MC_SetTriggerErrorFB](FunctionBlocks-Trigger-MC_SetTriggerErrorFB) (command error), motion blocks (`EmitterID`: when the motion becomes active) |

When the condition of a trigger function is met, the robot executes every action whose
`ListenerID` equals the `EmitterID`. One trigger can start several actions, and one action can be
started by several triggers. `ListenerID = 0` means "no trigger": the command runs at once as usual.

```mermaid
sequenceDiagram
  participant P as PLC / Python
  participant R as Robot controller
  P->>R: WriteDigitalOutputs (ListenerID 7, trigger processing mode)
  Note over R: buffered, waits for ID 7
  P->>R: MoveLinearAbsolute
  P->>R: SetTriggerMotion (EmitterID 7: 50 mm before the target)
  Note over R: robot moves ...
  R->>R: condition met: execute all actions with ListenerID 7
  R-->>P: WriteDigitalOutputs: InvocationCounter +1, OriginID = FollowID of the trigger
```

## Processing modes for actions

| `ProcessingMode` | The action ... |
|---|---|
| `TRIGGER_BUFFERED` | is queued in the sequence and runs once when triggered |
| `TRIGGER_ABORTING` | is queued; when triggered it empties the queue before it and runs once |
| `TRIGGER_ONCE` | runs once in parallel when triggered |
| `TRIGGER_CONTINUOUS` | is started by the trigger and then repeated until you deactivate it |
| `TRIGGER_MULTIPLE` | runs every time the trigger fires and stays waiting until you remove it |

Outputs of an action: `InvocationCounter` counts how often it was triggered, `OriginID` tells by
which trigger (the `FollowID` of the trigger function; negative when the trigger stopped it).

## Rules

- Send the action before or together with the trigger; a trigger without a waiting action only
  produces a warning.
- Actions run in every operation mode and robot state once they are triggered – plan the safety of
  triggered outputs like any other output of the cell.
- Trigger functions are part of the Extended profile ([MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB): Optional); check
  `RCSupportedFunctions` of your robot.
- To remove waiting actions, set their `ProcessingMode` to `DEACTIVATE` or stop the sequence with
  [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB).
