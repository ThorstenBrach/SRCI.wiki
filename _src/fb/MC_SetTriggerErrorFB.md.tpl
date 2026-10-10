## How it works

A **trigger function** that fires its `EmitterID` when the robot reports an error or a message –
for an automatic reaction (e.g. switch an output, stop) without waiting for the PLC.

- `Mode` chooses which events count: errors of all commands (`ANY_COMMAND`, default), of a command
  class (general, administrative, motion, periphery, extended commands), specific message codes
  (`SPECIFIC_…`, codes in `MessageCodes`, up to 16) or any message of the robot interpreter or
  robot controller.
- `IncludeParameterValidation` = TRUE also counts errors of the parameter checks of the robot.
- Only events of the robot controller count, not errors the library finds before sending.
- `EmitterID` (1 … 127) names the actions it starts; a negative value stops them instead. The
  default 0 is not valid – set it.
- `ListenerID` > 0: the watching itself only starts when another trigger fires this ID.
- `ProcessingMode`: `TRIGGER_ONCE` (default) – fires once, then `Done`; `TRIGGER_MULTIPLE` – fires
  every time until the block is executed again with `DEACTIVATE`.
- `MonitoringActive` is TRUE while the condition is watched. `EvaluateStartCondition` = TRUE also
  fires if the condition is already met when watching starts.
- Concept, IDs and outputs of the actions: [Triggers](Concepts-Triggers).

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

## See also

{{fb MC_ReactAtTriggerFB}} · [Diagnostics](Concepts-Diagnostics)
