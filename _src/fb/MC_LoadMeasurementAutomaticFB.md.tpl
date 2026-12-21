## How it works

The robot **measures the load at its flange** (gripper plus part) by itself: it moves some wrist
axes in a measuring motion, evaluates its drives and returns mass, centre of gravity and
inertia in `OutCmd.LoadData` (with `LoadDataAvailable` = TRUE). The result is **not stored**: write it
with {{fb MC_WriteLoadDataFB}} into a load number (the tool data refer to it with
`ToolData.LoadNo`).

**The robot moves.** The block is a command of the sequence (`SequenceFlag` primary or secondary,
`AbortingMode`): it starts when the motions before it are finished, like a motion command, and
reports `Active` while measuring. Keep the area around the wrist free and start from a position
well away from the software limits.

| `Mode` | Measuring motion | Parameters used |
|---|---|---|
| `ONE_POSITION` (default) | from one joint position | `Position_1`, optional ranges `Area_J3` … `Area_J6` |
| `CONFIGURATION_ANGLE` | from one position, turning by a configuration angle | `Position_1`, `ConfigurationAngle` [°] |
| `AREA` | within ranges of the wrist axes | `Area_J3` … `Area_J6` (two limits each, any order) [°] |
| `TWO_POSITIONS` | from two defined positions | `Position_1`, `Position_2` |

When to use it: after changing a gripper, or to check a load that the gripper data sheet does not
give exactly. Correct load data matter for path accuracy, collision detection and the life of the
gearboxes. If the robot cannot move freely through a measuring motion, use
{{fb MC_LoadMeasurementSequentialFB}} (you move the robot to the poses yourself).

{{figure fa_load_measurement}}

The upper row is this block: one command, the robot makes the measuring motion itself. The middle
row is the sequential measurement. Both end with `OutCmd.LoadData`, which you write into a load
number.

Behaviour over time: like a motion – `CommandBuffered` while waiting in the sequence, `Active` while
measuring, `Done` with the result. An interrupt pauses it (`CommandInterrupted`); a stop or an
aborting command ends it with `CommandAborted` (see
[Function block behavior](Concepts-FunctionBlockBehavior)). A measurement can take a while – use a
generous timeout.

Points to watch:

- `Mass` [kg]: the expected mass if you know it; it helps the robot controller.
- Measure without a part and with a part separately if the robot carries both states.
- Which modes and ranges a robot accepts differs between robots – see the vendor pages.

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

### C++

```cpp
MC_LoadMeasurementAutomaticFB meas;
meas.ParCmd.Position_1 = measure_pose;
meas.ParCmd.Mass = 2.5F;
client.execute(meas, 300.0);

MC_WriteLoadDataFB wr;
wr.ParCmd.LoadNo = 1;
wr.ParCmd.LoadData = meas.OutCmd.LoadData;
client.execute(wr);
```

## See also

{{fb MC_LoadMeasurementSequentialFB}} · {{fb MC_WriteLoadDataFB}}
