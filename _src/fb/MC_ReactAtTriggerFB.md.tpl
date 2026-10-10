## How it works

An **action** that lets the robot react by itself when a trigger with the same ID fires
(`ListenerID` = `EmitterID` of the trigger):

| `ReactionMode` | Reaction |
|---|---|
| `INTERRUPT` | pauses the sequence; continue with {{fb MC_GroupContinueFB}} |
| `GROUP_STOP` | stops and discards all motions, like {{fb MC_GroupStopFB}} |
| `DISABLE_ROBOT` | switches the drives off |
| `STOP_ACTUAL_MOTION_COMMAND` | ends the running motion and goes on with the next one in the buffer |
| `NO_REACTION` (default) | nothing – set a reaction |

- `ListenerID` must be > 0.
- `ProcessingMode`: `TRIGGER_ONCE` (default) reacts once; `TRIGGER_MULTIPLE` every time until
  `DEACTIVATE`.
- The reaction happens on the robot controller, without the delay of the PLC – e.g. stop when a
  force limit ({{fb MC_SetTriggerLimitFB}}) or an input ({{fb MC_SetTriggerRegisterFB}}) fires.

<!-- parameters -->

## Examples

<!-- st React -->
React.ParCmd.ReactionMode := TriggerReactionMode.GROUP_STOP;
React.ParCmd.ListenerID := 3;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReactAtTriggerFB
from srci.types import TriggerReactionMode

react = MC_ReactAtTriggerFB()
react.ParCmd.ReactionMode = TriggerReactionMode.GROUP_STOP
react.ParCmd.ListenerID = 3       # e.g. the EmitterID of a SetTriggerLimit
client.start(react)
```

## See also

{{fb MC_SetTriggerLimitFB}} · [Triggers](Concepts-Triggers)
