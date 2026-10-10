## How it works

A command **in the sequence** that holds the robot until a trigger with the same ID fires – e.g.
"wait until the part is present" between two motions, decided on the robot controller instead of
in the PLC.

- `ListenerID` (> 0) = `EmitterID` of the trigger that releases it.
- `ProcessingMode`: `TRIGGER_BUFFERED` (default) – appended to the sequence; `TRIGGER_ABORTING` –
  empties the sequence first. `SequenceFlag` primary or secondary.
- `ConditionalWait` decides whether a trigger that fires while the command is still waiting in the
  buffer already counts, or only one that fires when the robot has reached the command. Check the
  behavior of your robot.
- `Active` is TRUE while the robot waits. While the sequence is interrupted, triggers are ignored.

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

## See also

{{fb MC_SetTriggerRegisterFB}} · {{fb MC_WaitTimeFB}} · [Triggers](Concepts-Triggers)
