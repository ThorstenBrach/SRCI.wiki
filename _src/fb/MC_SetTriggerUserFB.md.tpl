## How it works

A **trigger function** fired by the program: the rising edge of `Execute` fires `EmitterID` and
starts (positive ID) or stops (negative ID) all actions with this `ListenerID`.

- `ProcessingMode`:
  - `TRIGGER_ONCE` (default): fires at once, next to the motions (`SequenceFlag` must be
    `NO_SEQUENCE`).
  - `TRIGGER_BUFFERED`: fires when the sequence reaches it, i.e. after the motions before it
    (`SequenceFlag` primary or secondary).
  - `TRIGGER_ABORTING`: like buffered, but empties the sequence first.
- With `TRIGGER_BUFFERED` this is the simplest way to switch something exactly between two
  motions without stopping the program in the PLC.
- The default `EmitterID` 0 is not valid – set it.

<!-- parameters -->

## Examples

<!-- st UserTrig -->
UserTrig.ParCmd.EmitterID := 7;
<!-- /st -->

### Python

```python
from srci.fb import MC_SetTriggerUserFB

fire = MC_SetTriggerUserFB()
fire.ParCmd.EmitterID = 7
client.execute(fire)
```

## See also

{{fb MC_ReactAtTriggerFB}} · [Triggers](Concepts-Triggers)
