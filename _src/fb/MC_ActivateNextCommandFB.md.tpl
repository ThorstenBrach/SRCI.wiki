## How it works

Ends the command that is running in the sequence and goes on with the next one in the buffer –
e.g. to cut a search motion short.

- `ProcessingMode` `PARALLEL` (default, `ListenerID` = 0): acts at once.
- As a trigger action (`TRIGGER_ONCE` / `TRIGGER_MULTIPLE`, `ListenerID` > 0) it acts when the trigger
  fires, e.g. "go on with the next motion as soon as the sensor input switches"
  ({{fb MC_SetTriggerRegisterFB}}).

<!-- parameters -->

## Examples

<!-- st Next -->
<!-- /st -->

### Python

```python
from srci.fb import MC_ActivateNextCommandFB

client.execute(MC_ActivateNextCommandFB())   # the running motion ends, the next one starts
```

## See also

{{fb MC_ReactAtTriggerFB}} · [Sequences](Concepts-Sequences)
