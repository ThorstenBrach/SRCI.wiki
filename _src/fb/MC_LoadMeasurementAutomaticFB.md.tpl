## How it works

The robot **measures the load** at its flange (gripper and part) by moving a few axes and returns
mass, centre of gravity and inertia in `OutCmd.LoadData` (`LoadDataAvailable`). Store the result with
{{fb MC_WriteLoadDataFB}}.

- `Mode`: from one position (`Position_1`, with optional ranges `Area_J3` … `Area_J5`), with a
  rotation of J6 (`CONFIGURATION_ANGLE`, at least ±30°), within ranges of J3 … J6 (`AREA`), or from two
  positions that differ only in J5 (180°) and J6 (`TWO_POSITIONS`).
- `Mass` [kg]: the expected mass, if known – improves the result.
- The measurement starts when the buffer is empty. The start position should be away from the software
  limits.

<!-- parameters -->

## Examples

<!-- st LoadMeas -->
LoadMeas.ParCmd.Mode := LoadMeasurementMode.ONE_POSITION;
LoadMeas.ParCmd.Position_1 := MeasurePose;
LoadMeas.ParCmd.Mass := 2.5;
<!-- done -->
NewLoad := LoadMeas.OutCmd.LoadData;
<!-- /st -->

### Python

```python
from srci.fb import MC_LoadMeasurementAutomaticFB, MC_WriteLoadDataFB

meas = MC_LoadMeasurementAutomaticFB()
meas.ParCmd.Position_1 = measure_pose
meas.ParCmd.Mass = 2.5
load = client.execute(meas, timeout=300.0).OutCmd.LoadData
wr = MC_WriteLoadDataFB()
wr.ParCmd.LoadNo, wr.ParCmd.LoadData = 1, load
client.execute(wr)
```

## See also

{{fb MC_LoadMeasurementSequentialFB}} · {{fb MC_WriteLoadDataFB}}
