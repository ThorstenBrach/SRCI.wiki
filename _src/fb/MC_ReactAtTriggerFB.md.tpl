## How it works

An **action** that makes the robot react by itself when a trigger fires: it waits in the robot
controller, and when a trigger function fires its `EmitterID` equal to this block's `ListenerID`,
the robot pauses, stops or switches its drives off – at once, without the round trip to the PLC.
Typical uses: stop when a force or current limit is exceeded ({{fb MC_SetTriggerLimitFB}}), when a
input of the robot changes ({{fb MC_SetTriggerRegisterFB}}) or when a command fails
({{fb MC_SetTriggerErrorFB}}).

| `ReactionMode` | Reaction |
|---|---|
| `INTERRUPT` | pauses the motion on the path; continue with {{fb MC_GroupContinueFB}} |
| `GROUP_STOP` | stops and discards the running and all buffered motions, like {{fb MC_GroupStopFB}} |
| `DISABLE_ROBOT` | switches the drives off (robot state "not enabled") |
| `STOP_ACTUAL_MOTION_COMMAND` | ends the running motion; the robot goes on with the next motion command |
| `NO_REACTION` (default) | nothing – always set a reaction |

{{figure calc_react_at_trigger}}

The chain, e.g. "stop when the force in Z exceeds 80 N":

1. Send **this action** first: `ListenerID` = 3, `ReactionMode` = `GROUP_STOP`.
2. Then the trigger function {{fb MC_SetTriggerLimitFB}} with `EmitterID` = 3.
3. Then the motions.

Behaviour: `ProcessingMode` `TRIGGER_ONCE` (default) reacts once and then ends with `Done`;
`TRIGGER_MULTIPLE` reacts every time the trigger fires until you send the block again with
`DEACTIVATE`. `CommandBuffered` is TRUE while the action waits. `OutCmd.InvocationCounter` counts
the reactions, `OutCmd.OriginID` tells which trigger caused it. The library refuses other processing
modes and a `ListenerID` of 0. The general rules are on [Triggers](Concepts-Triggers).

Points to watch:

- The reaction runs in every operation mode once it is triggered – plan it like any other stop
  function of the cell, but it is **not a safety function**.
- After `GROUP_STOP` or `DISABLE_ROBOT` the PLC program must notice the stop (aborted motion
  blocks, robot state) and recover.
- With `TRIGGER_ONCE`, send the action again for the next cycle.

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

### C++

```cpp
auto& react = client.create<MC_ReactAtTriggerFB>();
react.ParCmd.ReactionMode = TriggerReactionMode::GROUP_STOP;
react.ParCmd.ListenerID = 3;      // e.g. the EmitterID of a SetTriggerLimit
client.start(react);
```

## See also

{{fb MC_SetTriggerLimitFB}} · {{fb MC_GroupStopFB}} · [Triggers](Concepts-Triggers)
