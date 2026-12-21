## How it works

**Ends measurements of {{fb MC_MeasuringInputFB}} that still wait for their edge.** The robot does
not move and running motions are not affected; only the waiting measurement is removed.

- `MeasuringID` = 0 (default): all active measurements are ended.
- `MeasuringID` > 0: only the measurement with this ID – take it from `OutCmd.MeasuringID` of the
  measuring block, which is valid as soon as the measurement is active.

The ended measuring blocks report `CommandAborted` and deliver no positions. The abort block itself
reports `Done` when the robot controller has carried it out. It runs in parallel to the sequence
(no `ProcessingMode`).

Typical use: a search motion has reached its end and the sensor has not switched – end the
measurement, so that the measuring block becomes free again, and report "part not found". A
measuring block has no timeout of its own, so plan this case in every step chain that measures.

The figure shows this case: the search motion ends without an edge, and the measuring block waits
until the abort ends it.

{{figure fbb_abort_measuring}}

<!-- parameters -->

## Examples

<!-- st AbortProbe -->
AbortProbe.ParCmd.MeasuringID := Probe.OutCmd.MeasuringID;   // only this measurement; 0 = all
<!-- /st -->

### Python

```python
from srci.fb import MC_AbortMeasuringInputFB

client.execute(search_motion, timeout=60.0)
if not probe.Done:                                     # the sensor did not switch
    abort = MC_AbortMeasuringInputFB()
    abort.ParCmd.MeasuringID = probe.OutCmd.MeasuringID
    client.execute(abort)                              # probe reports CommandAborted
```

### C++

```cpp
client.execute(search_motion, 60.0);
bool switched = false;
client.call([&] { switched = probe.Done; });
if (!switched) {                                        // the sensor did not switch
    MC_AbortMeasuringInputFB abort;
    client.call([&] { abort.ParCmd.MeasuringID = probe.OutCmd.MeasuringID; });
    client.execute(abort);                              // probe reports CommandAborted
}
```

## See also

{{fb MC_MeasuringInputFB}} · {{fb MC_UnitMeasurementFB}}
