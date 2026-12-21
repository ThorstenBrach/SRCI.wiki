## How it works

**Latches the robot position at the moment a digital input of the robot controller changes.** The
robot controller watches the input itself and stores the Cartesian and the joint position at the
edge – the result does not depend on the PLC cycle or on the telegram delay. Typical uses: touch
probing, finding the edge of a part with a light barrier, measuring a part while the robot carries
it through a sensor.

The block only measures; it does not stop the robot. To stop or leave a motion when the sensor
switches, combine a trigger with {{fb MC_ActivateNextCommandFB}}, or use {{fb MC_SearchHardStopFB}}
to search until contact. For a distance or a time between two events use
{{fb MC_UnitMeasurementFB}}; for the current position without an edge
{{fb MC_ReadActualPositionFB}}.

{{figure add_measuring_input}}

**Over time:** the measurement runs in parallel to the motions. Start it **before** the motion that
passes the sensor. While it waits for the edge, the block is `Busy`; `OutCmd.MeasuringID` is already
valid then, so that {{fb MC_AbortMeasuringInputFB}} can end exactly this measurement. `Done` comes
when all edges of the chosen mode have come; then `OutCmd.Measurings` holds the result. The block
has no timeout of its own: if the edge never comes, it stays `Busy` until you end it with
{{fb MC_AbortMeasuringInputFB}} (it then reports `CommandAborted`).

**Parameters:**

- `Index` / `BitNumber`: byte and bit of the digital input register of the robot. Which inputs are
  fast enough for measuring depends on the robot – check its documentation.
- `MeasuringMode`:

| `MeasuringMode` | Edges | Result |
|---|---|---|
| `MEASUREMENT_AT_NEXT_RISING_EDGE` (default) | the next rising edge | `Measurings[1]` |
| `MEASUREMENT_AT_NEXT_FALLING_EDGE` | the next falling edge | `Measurings[1]` |
| `MEASUREMENT_AT_NEXT_EDGE` | the next two edges, whatever their direction | `[1]` first, `[2]` second |
| `MEASUREMENT_AT_TWO_EDGES_BEGIN_WITH_RISING` | a rising edge, then a falling edge | `[1]` rising, `[2]` falling |
| `MEASUREMENT_AT_TWO_EDGES_BEGIN_WITH_FALLING` | a falling edge, then a rising edge | `[1]` falling, `[2]` rising |

- Each result has `MeasuredCartesianPosition` with the `ToolNo` and `FrameNo` it refers to, and
  `MeasuredJointPosition`. With two edges, the difference of the two positions is the length the
  sensor saw (part length, gap width).

**Pitfalls:** a robot does not have to support every mode (see the vendor pages). The accuracy
depends on the speed and on how the robot latches the input – measure slowly when it matters.

<!-- parameters -->

## Examples

<!-- st Probe -->
Probe.ParCmd.MeasuringMode := MeasuringIoMode.MEASUREMENT_AT_TWO_EDGES_BEGIN_WITH_RISING;
Probe.ParCmd.Index := 1;
Probe.ParCmd.BitNumber := 0;
<!-- done -->
Edge := Probe.OutCmd.Measurings[1].MeasuredCartesianPosition;
PartLength := ABS(Probe.OutCmd.Measurings[2].MeasuredCartesianPosition.X - Edge.X);
<!-- /st -->

### Python

```python
from srci.fb import MC_MeasuringInputFB
from srci.types import MeasuringIoMode

probe = MC_MeasuringInputFB()
probe.ParCmd.MeasuringMode = MeasuringIoMode.MEASUREMENT_AT_TWO_EDGES_BEGIN_WITH_RISING
probe.ParCmd.Index, probe.ParCmd.BitNumber = 1, 0
client.start(probe)                            # armed before the robot moves
client.execute(pass_sensor, timeout=60.0)      # motion that carries the part through the sensor
client.wait_done(probe, timeout=5.0)
m = probe.OutCmd.Measurings
print("part length:", abs(m[2].MeasuredCartesianPosition.X - m[1].MeasuredCartesianPosition.X), "mm")
```

### C++

```cpp
auto& probe = client.create<MC_MeasuringInputFB>();
probe.ParCmd.MeasuringMode = MeasuringIoMode::MEASUREMENT_AT_TWO_EDGES_BEGIN_WITH_RISING;
probe.ParCmd.Index = 1;
probe.ParCmd.BitNumber = 0;
client.start(probe);                           // armed before the robot moves
client.execute(pass_sensor, 60.0);             // motion that carries the part through the sensor
client.wait_done(probe, 5.0);
const auto& m = probe.OutCmd.Measurings;
std::printf("part length: %.2f mm\n",
            std::abs(m[2].MeasuredCartesianPosition.X - m[1].MeasuredCartesianPosition.X));
```

## See also

{{fb MC_AbortMeasuringInputFB}} · {{fb MC_UnitMeasurementFB}} · {{fb MC_SearchHardStopFB}} · [Triggers](Concepts-Triggers)
