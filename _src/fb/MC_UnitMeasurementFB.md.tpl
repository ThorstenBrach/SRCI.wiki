## How it works

**Measures a distance or a time on the robot controller** while `Enable` is TRUE – between two
moments that you mark with an edge of `NewMeasurement` or with triggers. The robot measures, so the
result is not falsified by the PLC cycle. Typical uses: the length of a glue bead, the distance
travelled during a search, the cycle time of a section of the program.

{{figure add_unit_measurement}}

| `MeasuringMode` | Result in `OutCmd.Result` |
|---|---|
| `VECTOR_LENGTH` (default) | straight distance between start and end point [mm] |
| `SEGMENT_LENGTH` | length of the path travelled between the two points [mm] |
| `TIME_DURATION` | time between start and end [ms] |

**Over time** – two ways to mark start and end:

- **Without trigger** (`ListenerID` 0, `TriggerMode` `NO_TRIGGER`): the first rising edge of
  `ParCmd.NewMeasurement` starts the measurement. Each further rising edge ends the running
  measurement, puts its value into `OutCmd.Result` and starts the next one. Give the PLC edge at the
  moment that matters – the delay of one telegram is in the result.
- **With trigger** (`ListenerID` > 0): a trigger function with this `EmitterID` starts and stops the
  measurement ([Triggers](Concepts-Triggers)); `TriggerMode` `POSITIVE_START_NEGATIVE_STOP` – start
  with the positive and stop with the negative trigger event, `POSITIVE_START_STOP` – each positive
  event starts or stops. This is exact to the robot's own timing.

`OutCmd.MeasurementActive` is TRUE while a measurement runs. Changes of the parameters are sent
again while the block is enabled (`ParameterAccepted`); a change of `MeasuringMode` during an active
measurement is refused by the robot with an error.

For the position at a sensor edge use {{fb MC_MeasuringInputFB}}.

<!-- parameters -->

## Examples

<!-- st Meas -->
Meas.ParCmd.MeasuringMode := MeasuringUnitMode.SEGMENT_LENGTH;
<!-- done -->
Meas.ParCmd.NewMeasurement := NextPart;    // edge: result of the last part
PathLength := Meas.OutCmd.Result;
<!-- /st -->

### Python

```python
from srci.fb import MC_UnitMeasurementFB
from srci.types import MeasuringUnitMode

m = MC_UnitMeasurementFB()
m.ParCmd.MeasuringMode = MeasuringUnitMode.SEGMENT_LENGTH
client.enable(m)
client.set(m.ParCmd, NewMeasurement=True)      # start
client.execute(path_motion, timeout=60.0)
client.set(m.ParCmd, NewMeasurement=False)
client.set(m.ParCmd, NewMeasurement=True)      # next edge: stop and read
print(m.OutCmd.Result, "mm")
```

### C++

```cpp
auto& m = client.create<MC_UnitMeasurementFB>();
m.ParCmd.MeasuringMode = MeasuringUnitMode::SEGMENT_LENGTH;
client.enable(m);
client.call([&] { m.ParCmd.NewMeasurement = true; });   // start
client.execute(path_motion, 60.0);
client.call([&] { m.ParCmd.NewMeasurement = false; });
client.run();                                           // one cycle, so that the block sees the change
client.call([&] { m.ParCmd.NewMeasurement = true; });   // next edge: stop and read
client.call([&] { std::printf("%.2f mm\n", m.OutCmd.Result); });
```

## See also

{{fb MC_MeasuringInputFB}} · {{fb MC_SetTriggerMotionFB}} · [Triggers](Concepts-Triggers)
