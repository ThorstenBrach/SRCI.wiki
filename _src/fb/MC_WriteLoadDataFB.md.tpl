## How it works

Writes the load data (payload) number `ParCmd.LoadNo` to the robot controller. The robot stores it permanently
and uses it from the next motion on that refers to this number; a running motion keeps the
values it started with.

- Correct load data matter: too small values make the robot overshoot and can trigger collision
  detection, too large values slow it down.
- Loads can also be measured by the robot (`MC_LoadMeasurementAutomaticFB`, Optional profile).
- If the robot does not have this number, or does not allow writing it, it answers with an error.
- If synchronization is configured in the {{fb MC_RobotTaskFB}}, the PLC copy
  (`LoadData` array, in Python `client.program.loads[n]`) and the robot are kept in step; see
  [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data). Write either with this
  block or through the synchronization, not both for the same number.

<!-- parameters -->

## Examples

### Structured Text

```iecst
WriteLoad.ParCmd.LoadNo       := 1;
WriteLoad.ParCmd.LoadData := GripperLoad;
WriteLoad(Execute := Save, AxesGroup := AxesGroup);
```

### Python

```python
from srci.fb import MC_WriteLoadDataFB

block = MC_WriteLoadDataFB()
block.ParCmd.LoadNo = 1
d = block.ParCmd.LoadData
d.Mass = 2.5                            # kg, gripper + part
d.X, d.Y, d.Z = 0.0, 0.0, 80.0          # centre of gravity from the flange [mm]
client.execute(block)
```

## See also

{{fb MC_ReadLoadDataFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
