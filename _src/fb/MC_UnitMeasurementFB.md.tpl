## How it works

Measures a **distance or time** on the robot controller while `Enable` is TRUE: the straight distance
between start and end point (`VECTOR_LENGTH`), the length of the path travelled (`SEGMENT_LENGTH`), or
the duration (`TIME_DURATION`); result in `OutCmd.Result`.

- Without trigger (`ListenerID` 0): each rising edge of `NewMeasurement` ends the running measurement
  and starts the next; `Result` shows the last completed one.
- With trigger (`ListenerID` > 0): start and stop come from a trigger function, chosen with
  `TriggerMode` (e.g. start on the positive, stop on the negative trigger).
- `OutCmd.MeasurementActive` while measuring.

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

## See also

[Triggers](Concepts-Triggers)
