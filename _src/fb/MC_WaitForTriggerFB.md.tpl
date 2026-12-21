## How it works

A command **in the sequence** that holds the robot until a trigger fires: the motions before it are
completed, then the robot waits, and the commands behind it start only when a trigger function fires
an `EmitterID` equal to this block's `ListenerID`. Typical use: "wait at the station until the part
is present" – decided on the robot controller from its own input, without a round trip to the PLC,
while the PLC has already sent the following motions.

{{figure calc_wait_commands}}

A fixed pause is {{fb MC_WaitTimeFB}}; a wait decided by the PLC is simply not sending the next
motion yet. Typical trigger functions are {{fb MC_SetTriggerRegisterFB}} (input, register) and
{{fb MC_SetTriggerUserFB}} (fired by the PLC).

- `ListenerID` (> 0) = `EmitterID` of the trigger that releases the wait; 0 is refused.
- `ProcessingMode`: `TRIGGER_BUFFERED` (default) appends the wait to the sequence;
  `TRIGGER_ABORTING` empties the sequence first. `SequenceFlag`: `PRIMARY_SEQUENCE` (default) or
  `SECONDARY_SEQUENCE`.
- `ConditionalWait` decides **from when a trigger counts**:
  - FALSE (default): as soon as the command is buffered – a trigger that fires while the robot is
    still on its way already releases the wait, and the robot goes on without waiting.
  - TRUE: only once the command is active – a trigger must fire after the robot has arrived.

Behaviour over time: `CommandBuffered` while the command waits in the sequence, `Active` while the
robot waits for the trigger, `Done` when it was released. `CommandInterrupted` while the sequence is
interrupted – triggers are ignored then – and `CommandAborted` if the sequence is stopped (see
[Function block behavior](Concepts-FunctionBlockBehavior)). `OutCmd.InvocationCounter` and
`OriginID` tell that and by which trigger it was released.

Points to watch:

- Make sure the trigger function is active **before** the robot reaches the wait, otherwise the
  robot waits for ever. Plan a timeout in the PLC (e.g. on `Active`) and a way out
  ({{fb MC_GroupStopFB}}).
- With an edge condition (e.g. rising edge of an input) a signal that is already TRUE does not fire
  – set `EvaluateStartCondition` of the trigger function.

<!-- parameters -->

## Examples

<!-- st Wait -->
Wait.ParCmd.ListenerID := 7;     // released by EmitterID 7
<!-- /st -->

### Python

```python
from srci.fb import MC_WaitForTriggerFB

client.start(move_to_station)      # motion blocks prepared before
wait = MC_WaitForTriggerFB()
wait.ParCmd.ListenerID = 7
client.start(wait)                 # the robot waits here ...
client.start(move_on)              # ... until a trigger with EmitterID 7 fires
```

### C++

```cpp
client.start(move_to_station);     // motion blocks prepared before
auto& wait = client.create<MC_WaitForTriggerFB>();
wait.ParCmd.ListenerID = 7;
client.start(wait);                // the robot waits here ...
client.start(move_on);             // ... until a trigger with EmitterID 7 fires
```

## See also

{{fb MC_SetTriggerRegisterFB}} · {{fb MC_WaitTimeFB}} · [Triggers](Concepts-Triggers)
