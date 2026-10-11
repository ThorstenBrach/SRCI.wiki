## How it works

**Measures the robot position at an edge of a digital input** – touch probing, part detection on the
fly. The robot latches the Cartesian and joint position at the moment of the edge.

- Input: byte `Index` and `BitNumber`. `MeasuringMode`: next rising edge (default), next falling edge,
  next edge, or two edges (starting with rising or falling).
- Result in `OutCmd.Measurings[1]` (and `[2]` for two edges): `MeasuredCartesianPosition` with tool and
  frame, `MeasuredJointPosition`. `MeasuringID` identifies the measurement.
- The measurement stays active until the edge comes or {{fb MC_AbortMeasuringInputFB}} ends it.

<!-- parameters -->

## Examples

<!-- st Probe -->
Probe.ParCmd.Index := 1;
Probe.ParCmd.BitNumber := 0;
<!-- done -->
Edge := Probe.OutCmd.Measurings[1].MeasuredCartesianPosition;
<!-- /st -->

### Python

```python
from srci.fb import MC_MeasuringInputFB

probe = MC_MeasuringInputFB()
probe.ParCmd.Index, probe.ParCmd.BitNumber = 1, 0
client.start(probe)
client.execute(search_motion, timeout=60.0)    # the robot moves over the sensor
client.wait_done(probe, timeout=5.0)
print(probe.OutCmd.Measurings[1].MeasuredCartesianPosition)
```

## See also

{{fb MC_AbortMeasuringInputFB}} · {{fb MC_SearchHardStopFB}}
