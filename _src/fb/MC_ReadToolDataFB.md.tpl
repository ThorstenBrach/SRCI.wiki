## How it works

Reads one **tool** (TCP definition) from the robot controller. `ParCmd.ToolNo` selects it; the
result is in `OutCmd.ToolData` ({{type ToolData}}), and `OutCmd.ToolNoReturn` tells which number
was read.

A tool describes the tip of the gripper or torch (TCP) relative to the flange: position X/Y/Z
[mm], orientation Rx/Ry/Rz [°], the number of the load data that belongs to it (`LoadNo`), a
physical tool `ID` and whether the tool is mounted on the flange or stands fixed in the cell
(`ExternalTCP`).

Tool and load are measured from the flange, a frame from its `ReferenceFrame`:

{{figure fc_tool_load_frame}}

**ToolNo.** `1 … 254` = defined tools (start value 1), `0` = the flange itself (it cannot be changed),
`-1` = the tool the robot uses right now – `ToolNoReturn` then tells which one it is. A number
above the highest tool index of the robot ends with `ERR_TOOLNO_UNAVAILABLE`, a number outside
−1 … 254 with `ERR_TOOLNO_RANGE`.

**PLC copy.** With `UpdateSystemData = TRUE` (default) a successful read also stores the values in
the PLC copy of the tools (`ToolData` array of the {{fb MC_RobotTaskFB}}, in Python
`client.program.tools[n]`, in C++ `client.program().tools[n]`) in the element with the index `ToolNoReturn`. If the array has no such
element, the block reports the warning `WARN_SAVE_TOOL_FAILED`. The RobotTask reads the tools by
itself during the synchronization (if configured, see
[RobotTask and initialization](Concepts-RobotTask#synchronization-of-data)); use this block when
you need one tool now, e.g. after it was measured on the robot.

How a read (also with `-1`) and a write keep the PLC copy in step – shown for tools; frames and
loads work the same way:

{{figure fc_system_data_copy}}

**When to use it.** Check which TCP is active before a measurement, show tool data on an HMI, or
read a tool, correct it on the PLC and write it back with {{fb MC_WriteToolDataFB}}. The load of
the tool is read with {{fb MC_ReadLoadDataFB}}. The block has no `ProcessingMode`; it runs at once,
next to the motions.

<!-- parameters -->

## Examples

<!-- st ReadTool -->
ReadTool.ParCmd.ToolNo := 1;
<!-- done -->
MyTool := ReadTool.OutCmd.ToolData;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadToolDataFB

block = MC_ReadToolDataFB()
block.ParCmd.ToolNo = -1                       # the active tool
out = client.execute(block).OutCmd
data = out.ToolData
print(f"tool {out.ToolNoReturn}: X={data.X} Y={data.Y} Z={data.Z}  load {data.LoadNo}")
```

### C++

```cpp
MC_ReadToolDataFB block;
block.ParCmd.ToolNo = -1;                      // the active tool
const auto& out = client.execute(block).OutCmd;
const auto& data = out.ToolData;
std::printf("tool %d: X=%.1f Y=%.1f Z=%.1f  load %d\n", out.ToolNoReturn, data.X, data.Y, data.Z, data.LoadNo);
```

## See also

{{fb MC_WriteToolDataFB}} · {{fb MC_ReadLoadDataFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames) · [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data)
