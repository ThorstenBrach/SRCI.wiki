## How it works

Reads the load data (payload) number `ParCmd.LoadNo` from the robot controller. The result is in
`OutCmd.LoadData` ({{type LoadData}}); `OutCmd.LoadNoReturn` repeats the number that was read.

A load describes what the robot carries at the flange (gripper and part): `Mass` [kg], centre of
gravity X/Y/Z [mm] relative to the flange, orientation of the principal axes Rx/Ry/Rz [°] and the
moments of inertia Ix/Iy/Iz [kg·m²]. The robot needs it for its dynamics and for collision
detection; tools refer to it with `LoadNo`.
- With `UpdateSystemData = TRUE` (default) the values are also stored in the PLC copy
  (`LoadData` array of the {{fb MC_RobotTaskFB}}, in Python `client.program.loads[n]`).
- The {{fb MC_RobotTaskFB}} reads all loads by itself during the synchronization (if configured);
  call this block when you need one value now.

<!-- parameters -->

## Examples

### Structured Text

```iecst
ReadLoad.ParCmd.LoadNo := 1;
ReadLoad(Execute := ReadNow, AxesGroup := AxesGroup);
IF ( ReadLoad.Done )
THEN
  MyLoad := ReadLoad.OutCmd.LoadData;
  ReadNow := FALSE;
END_IF
```

### Python

```python
from srci.fb import MC_ReadLoadDataFB

block = MC_ReadLoadDataFB()
block.ParCmd.LoadNo = 1
data = client.execute(block).OutCmd.LoadData
print(f"mass {data.Mass} kg, centre of gravity Z={data.Z} mm")
```

## See also

{{fb MC_WriteLoadDataFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames) · [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data)
