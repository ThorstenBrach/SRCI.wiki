## How it works

A **trigger function** that watches an input, output or register on the robot controller and
fires its `EmitterID` when a condition is met – e.g. "start the action when input 3 gets TRUE" or
"when register 5 exceeds 100".

- `TriggerMode` chooses what is watched and how (the default `INVALID` must be changed):
  digital inputs / outputs (`Index` = byte, `BitIndex` = bit; rising, falling or both edges),
  analog inputs / outputs, integer and real registers (`Index` = channel or register; above, below,
  entering or leaving a range).
- Thresholds: `IntValue[1]` / `RealValue[1]` = threshold, `[2]` = second threshold or upper limit of the
  range (`[1]` < `[2]`).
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

<!-- st TrigIn -->
TrigIn.ParCmd.TriggerMode := TriggerModeIo.DIGITAL_INPUT_RISING_EDGE;
TrigIn.ParCmd.Index := 1;
TrigIn.ParCmd.BitIndex := 2;
TrigIn.ParCmd.EmitterID := 7;
<!-- /st -->

### Python

```python
from srci.fb import MC_SetTriggerRegisterFB
from srci.types import TriggerModeIo

trig = MC_SetTriggerRegisterFB()
trig.ParCmd.TriggerMode = TriggerModeIo.DIGITAL_INPUT_RISING_EDGE
trig.ParCmd.Index, trig.ParCmd.BitIndex = 1, 2
trig.ParCmd.EmitterID = 7          # starts all actions with ListenerID 7
client.start(trig)
```

## See also

{{fb MC_ReactAtTriggerFB}} · {{fb MC_WaitForTriggerFB}} · [Triggers](Concepts-Triggers)
