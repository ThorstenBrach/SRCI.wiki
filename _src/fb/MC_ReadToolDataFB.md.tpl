## How it works

Reads the tool data (TCP) number `ParCmd.ToolNo` from the robot controller. The result is in
`OutCmd.ToolData` ({{type ToolData}}); `OutCmd.ToolNoReturn` repeats the number that was read.

A tool describes the tip of the gripper or torch (TCP) relative to the flange: position X/Y/Z
[mm], orientation Rx/Ry/Rz [°], the number of the load data that belongs to it (`LoadNo`), a
physical tool `ID` and whether the tool is mounted on the flange or stands fixed in the cell
(`ExternalTCP`).

- Tool 0 is the flange itself and cannot be changed; tools 1 … 254 can be defined.
- With `UpdateSystemData = TRUE` (default) the values are also stored in the PLC copy
  (`ToolData` array of the {{fb MC_RobotTaskFB}}, in Python `client.program.tools[n]`).
- The {{fb MC_RobotTaskFB}} reads all tools by itself during the synchronization (if configured);
  call this block when you need one value now.

<!-- parameters -->

## Examples

### Structured Text

```iecst
ReadTool.ParCmd.ToolNo := 1;
ReadTool(Execute := ReadNow, AxesGroup := AxesGroup);
IF ( ReadTool.Done )
THEN
  MyTool := ReadTool.OutCmd.ToolData;
  ReadNow := FALSE;
END_IF
```

### Python

```python
from srci.fb import MC_ReadToolDataFB

block = MC_ReadToolDataFB()
block.ParCmd.ToolNo = 1
data = client.execute(block).OutCmd.ToolData
print(f"TCP: X={data.X} Y={data.Y} Z={data.Z}  load {data.LoadNo}")
```

## See also

{{fb MC_WriteToolDataFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames) · [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data)
