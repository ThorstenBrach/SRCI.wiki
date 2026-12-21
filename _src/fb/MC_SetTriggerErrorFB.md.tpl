## How it works

A **trigger function** that watches the errors and messages of the robot controller and fires its
`EmitterID` when a matching one occurs. The actions with this `ListenerID` then run at once in the
robot controller – e.g. switch a warning output on with {{fb MC_WriteDigitalOutputsFB}}, stop the
robot with {{fb MC_ReactAtTriggerFB}}, or read the position at the moment of the fault with
{{fb MC_ReadActualPositionFB}}. The PLC still gets the error at its own blocks; the trigger only
saves the delay until the PLC reacts.

`Mode` chooses which events count:

| `Mode` | Fires on |
|---|---|
| `ANY_COMMAND` (default) | an error of any command |
| `GENERAL_COMMANDS`, `ADMINISTRATIVE_COMMANDS`, `MOVE_COMMANDS`, `PERIPHERY_COMMANDS`, `EXTENDED_COMMANDS` | an error of a command of this class |
| `SPECIFIC_COMMAND_OR_RI_MESSAGE`, `SPECIFIC_RC_OR_RA_MESSAGE_CODE` | one of the codes in `MessageCodes` (up to 16) |
| `ANY_RI_MESSAGE_CODE`, `ANY_RC_OR_RA_MESSAGE_CODE` | any message of the robot interpreter / of the robot controller and arm |

- `IncludeParameterValidation` = TRUE (for the command classes) also counts commands that the robot
  controller refused because of wrong parameters.
- Only events of the robot controller count – errors that the library finds before sending a
  command never reach the robot.

{{figure fa_trigger_error}}

In the animation `Mode` = `MOVE_COMMANDS`: only the errors of motion commands fire the trigger;
the other events pass without effect.

The IDs:

- `EmitterID` (1 … 127) starts the actions with this `ListenerID`; a negative value stops them. The
  default 0 does not connect anything – set it.
- `ListenerID` > 0: the watching itself only starts when another trigger fires this ID.

Behaviour: `ProcessingMode` `TRIGGER_ONCE` (default) fires once and then ends with `Done`;
`TRIGGER_MULTIPLE` fires every time until you send the block again with `DEACTIVATE`.
`CommandBuffered` is TRUE when the robot controller has accepted the block, `MonitoringActive` while
the events are watched. `OutCmd.FollowID` identifies this trigger in the `OriginID` of the actions it
started. Concept and rules: [Triggers](Concepts-Triggers).

Points to watch:

- Send the actions first, then this block; otherwise the first event finds no waiting action.
- Which message codes a robot reports is robot specific – see the vendor pages and
  [Diagnostics](Concepts-Diagnostics).

<!-- parameters -->

## Examples

<!-- st ErrTrig -->
ErrTrig.ParCmd.Mode := ErrorTriggerMode.MOVE_COMMANDS;
ErrTrig.ParCmd.EmitterID := 9;
<!-- /st -->

### Python

```python
from srci.fb import MC_SetTriggerErrorFB
from srci.types import ErrorTriggerMode, ProcessingMode

trig = MC_SetTriggerErrorFB()
trig.ParCmd.Mode = ErrorTriggerMode.MOVE_COMMANDS
trig.ParCmd.EmitterID = 9
trig.ProcessingMode = ProcessingMode.TRIGGER_MULTIPLE
client.start(trig)
```

### C++

```cpp
auto& trig = client.create<MC_SetTriggerErrorFB>();
trig.ParCmd.Mode = ErrorTriggerMode::MOVE_COMMANDS;
trig.ParCmd.EmitterID = 9;
trig.ProcessingMode = ProcessingMode::TRIGGER_MULTIPLE;
client.start(trig);
```

## See also

{{fb MC_ReactAtTriggerFB}} · [Diagnostics](Concepts-Diagnostics) · [Triggers](Concepts-Triggers)
