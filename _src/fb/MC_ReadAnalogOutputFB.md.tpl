## How it works

Reads the current value of one **analog output** of the robot controller – the counterpart of
{{fb MC_WriteAnalogOutputFB}}. `ParCmd.Index` selects the output (1 … 32); the default 0 is not
valid and ends with `ERR_INVALID_PAR_CMD`. `OutCmd.Value` returns the value, `OutCmd.Unit` its unit
(`VOLT` or `AMPERE`).

**When to use it.** Check what the robot program, a trigger action or another PLC block has
written, e.g. the set value of a glue pump or a welding current, or show it on an HMI. To read the
analog inputs use {{fb MC_ReadAnalogInputFB}}.

The robot controller sits between the PLC and the signals: inputs come from the device, outputs go
to it, and the PLC reads both through the robot.

{{figure fc_robot_io}}

**ProcessingMode** (see [Sequences](Concepts-Sequences#where-other-commands-go-processingmode)):

- `PARALLEL` (default): once, at once.
- `BUFFERED` (with `SequenceFlag` `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE`): after the motions
  before it – useful to confirm a value that a buffered {{fb MC_WriteAnalogOutputFB}} has set.
- `CONTINUOUS`: a new value whenever the output changes; `Valid` stays TRUE until
  `ProcessingMode` `DEACTIVATE` and a new rising edge of `Execute` end it.
- Trigger modes with `ListenerID` > 0: read when the trigger fires and report
  `InvocationCounter` and `OriginID` (see [Triggers](Concepts-Triggers)).

<!-- parameters -->

## Examples

<!-- st Aout -->
Aout.ParCmd.Index := 1;
<!-- done -->
ActualSetpoint := Aout.OutCmd.Value;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadAnalogOutputFB

aout = MC_ReadAnalogOutputFB()
aout.ParCmd.Index = 1
out = client.execute(aout).OutCmd
print(out.Value, out.Unit.name)
```

### C++

```cpp
MC_ReadAnalogOutputFB aout;
aout.ParCmd.Index = 1;
const auto& out = client.execute(aout).OutCmd;
std::printf("%.3f%s\n", out.Value, out.Unit == UnitType::VOLT ? " V" : "");
```

## See also

{{fb MC_WriteAnalogOutputFB}} · {{fb MC_ReadAnalogInputFB}} · {{fb MC_ReadDigitalOutputsFB}}
