## How it works

Writes the tool data (TCP) number `ParCmd.ToolNo` to the robot controller. The robot stores it permanently
and uses it from the next motion on that refers to this number; a running motion keeps the
values it started with.

- Tool 0 (flange) cannot be written; use 1 … 254.
- `LoadNo` should point to load data that matches the tool, so that the robot knows the mass it
  carries (see {{fb MC_WriteLoadDataFB}}).
- If the robot does not have this number, or does not allow writing it, it answers with an error.
- If synchronization is configured in the {{fb MC_RobotTaskFB}}, the PLC copy
  (`ToolData` array, in Python `client.program.tools[n]`) and the robot are kept in step; see
  [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data). Write either with this
  block or through the synchronization, not both for the same number.

<!-- parameters -->

## Examples

### Structured Text

```iecst
WriteTool.ParCmd.ToolNo       := 1;
WriteTool.ParCmd.ToolData := GripperTool;
WriteTool(Execute := Save, AxesGroup := AxesGroup);
```

### Python

```python
from srci.fb import MC_WriteToolDataFB

block = MC_WriteToolDataFB()
block.ParCmd.ToolNo = 1
d = block.ParCmd.ToolData
d.X, d.Y, d.Z = 0.0, 0.0, 150.0        # TCP 150 mm in front of the flange
d.Rx, d.Ry, d.Rz = 0.0, 0.0, 0.0
d.LoadNo = 1                            # load data of the gripper
client.execute(block)
```

## See also

{{fb MC_ReadToolDataFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
