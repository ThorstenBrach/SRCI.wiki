## How it works

Reads one **analog input** of the robot controller, e.g. a pressure, distance or force sensor
wired to the robot. `ParCmd.Index` selects the input (1 … 32); the default 0 is not valid and ends
with `ERR_INVALID_PAR_CMD`, so always set it. `OutCmd.Value` returns the value as the robot scales
it, `OutCmd.Unit` its unit (`VOLT` or `AMPERE`). Which inputs exist and how they are scaled is
configured on the robot – check the robot documentation.

**When to use it.** Sensors wired to the PLC are read by the PLC directly; this block is for
signals that end at the robot. To read what the robot outputs use {{fb MC_ReadAnalogOutputFB}}, for
digital signals {{fb MC_ReadDigitalInputsFB}}.

The robot controller sits between the PLC and the signals: inputs come from the device, outputs go
to it, and the PLC reads both through the robot.

{{figure fc_robot_io}}

**ProcessingMode** (see [Sequences](Concepts-Sequences#where-other-commands-go-processingmode)):

- `PARALLEL` (default): read once, at once, also during a motion.
- `BUFFERED` (with `SequenceFlag` `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE`): read after the
  motions before it, e.g. the sensor value when the robot has reached the measuring position.
- `CONTINUOUS`: a new value whenever the input changes; `Valid` stays TRUE until the block is ended
  with `ProcessingMode` `DEACTIVATE` and a new rising edge of `Execute`.
- Trigger modes with `ListenerID` > 0: read at the moment a trigger fires (see
  [Triggers](Concepts-Triggers)); `InvocationCounter` and `OriginID` tell which trigger.

<!-- parameters -->

## Examples

<!-- st Ain -->
Ain.ParCmd.Index := 1;
<!-- done -->
Pressure := Ain.OutCmd.Value;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadAnalogInputFB

ain = MC_ReadAnalogInputFB()
ain.ParCmd.Index = 1
out = client.execute(ain).OutCmd
print(out.Value, out.Unit.name)
```

### C++

```cpp
MC_ReadAnalogInputFB ain;
ain.ParCmd.Index = 1;
const auto& out = client.execute(ain).OutCmd;
std::printf("%.3f%s\n", out.Value, out.Unit == UnitType::VOLT ? " V" : "");
```

## See also

{{fb MC_ReadAnalogOutputFB}} · {{fb MC_WriteAnalogOutputFB}} · {{fb MC_ReadDigitalInputsFB}} · {{fb MC_SetTriggerRegisterFB}}
