## How it works

A **trigger function** that watches an input, an output or a register of the robot controller and
fires its `EmitterID` when a condition is met – e.g. "input 3 becomes TRUE", "analog input 1 exceeds
a threshold" or "integer register 5 leaves the range 10 … 20". The actions with this `ListenerID` then run at
once in the robot controller. Typical uses: release a waiting sequence when a part sensor switches
({{fb MC_WaitForTriggerFB}}), put the tracking frame on a part when a light barrier is interrupted
({{fb MC_RedefineTrackingPosFB}}), stop on a signal ({{fb MC_ReactAtTriggerFB}}), or read the position
at the moment of a probe signal ({{fb MC_ReadActualPositionFB}}).

`TriggerMode` chooses the signal and the condition – the default `INVALID` is refused:

| `TriggerMode` | Signal | Address | Condition |
|---|---|---|---|
| `DIGITAL_INPUT_…`, `DIGITAL_OUTPUT_…` | digital input / output | `Index` = byte, `BitIndex` = bit | rising edge, falling edge, or both |
| `ANALOG_INPUT_…`, `ANALOG_OUTPUT_…` | analog input / output | `Index` = channel | thresholds or range in `RealValue` |
| `INTEGER_REGISTER_…` | integer register | `Index` = register | thresholds or range in `IntValue` |
| `REAL_REGISTER_…` | real register | `Index` = register | thresholds or range in `RealValue` |

For analog values and registers the condition is: exceeding or falling below a threshold
(`…_EXCEEDING_…`, `…_FALLING_BELOW_…`), or entering or leaving a range (`…_ENTERING_…`,
`…_LEAVING_…`). `[1]` holds the threshold or the lower limit, `[2]` the second threshold or the upper
limit (`[1]` < `[2]`). The `…_INVERTED` variants are defined by the robot controller – check the robot
documentation.

{{figure fa_trigger_conditions}}

Each dot marks a moment at which the trigger fires for this `TriggerMode`: edges of a digital signal
above, threshold and range conditions of a value below.

The IDs:

- `EmitterID` (1 … 127) starts the actions with this `ListenerID`; a negative value stops them. The
  default 0 does not connect anything – set it.
- `ListenerID` > 0: the watching itself only starts when another trigger fires this ID.

Behaviour: `ProcessingMode` `TRIGGER_ONCE` (default) fires once and then ends with `Done`;
`TRIGGER_MULTIPLE` fires on every event until you send the block again with `DEACTIVATE`.
`MonitoringActive` is TRUE while the signal is watched. An edge condition reacts to a change only;
with `EvaluateStartCondition` = TRUE the trigger also fires if the condition is already met when
watching starts. Concept and rules: [Triggers](Concepts-Triggers).

Points to watch:

- Send the actions first, then this block.
- The addresses are those of the robot controller's I/O and registers, not of the PLC.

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

### C++

```cpp
auto& trig = client.create<MC_SetTriggerRegisterFB>();
trig.ParCmd.TriggerMode = TriggerModeIo::DIGITAL_INPUT_RISING_EDGE;
trig.ParCmd.Index = 1;
trig.ParCmd.BitIndex = 2;
trig.ParCmd.EmitterID = 7;         // starts all actions with ListenerID 7
client.start(trig);
```

## See also

{{fb MC_ReactAtTriggerFB}} · {{fb MC_WaitForTriggerFB}} · [Triggers](Concepts-Triggers)
