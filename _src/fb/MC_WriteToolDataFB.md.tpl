## How it works

Writes the **tool data** number `ParCmd.ToolNo` to the robot controller: where the tool center
point (TCP) lies relative to the flange (`X`, `Y`, `Z` [mm]) and how the tool coordinate system is
turned (`Rx`, `Ry`, `Rz` [°]). The robot stores the tool permanently. Every motion that uses this
`ToolNo` then moves the new TCP along its path; a motion that is already running keeps the values it
started with.

Tool and load are measured from the flange, a frame from its `ReferenceFrame`:

{{figure fc_tool_load_frame}}

**When to use it:** after a tool change or a new measurement of the TCP, or when the PLC is the
master of the tool data (from a recipe or a database). To calculate a TCP from taught points, see
{{fb MC_CalculateToolFB}}.

**The data:**

- `LoadNo` points to the load data of this tool (mass and centre of gravity, see
  {{fb MC_WriteLoadDataFB}}). Write the load first, so that the robot knows what it carries.
- `ExternalTCP` TRUE: the tool stands in the cell and the robot carries the part (stationary tool);
  FALSE: the tool is on the flange.
- `ID` identifies the physical tool (default 0). `Timestamp` tells the synchronization which side
  changed last (only used with `AUTOMATIC`).

**Range:** `ToolNo` 0 … 254 and not above the highest tool number of the robot. Tool 0 stands for the
flange itself; most robots refuse to change it, so use 1 … 254. The block refuses non-numeric values
(NaN).

**When it is written** (`ProcessingMode`, `SequenceFlag`): `PARALLEL` (default, with `NO_SEQUENCE`)
at once; `BUFFERED` / `ABORTING` with `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE` in the sequence,
after the motions before it – useful when a tool change happens inside a buffered program. Other
modes are refused.

**PLC copy:** when the robot has accepted the tool, the block also updates the PLC copy (`ToolData[n]` of the {{fb MC_RobotTaskFB}}, in Python `client.program.tools[n]`, in C++ `client.program().tools[n]`), so PLC and robot stay in step. A refused write leaves the PLC copy unchanged. How the copy is compared with the robot at the start-up and later is set with the synchronization modes, see [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data).

How a read (also with `-1`) and a write keep the PLC copy in step – shown for tools; frames and
loads work the same way:

{{figure fc_system_data_copy}}

<!-- parameters -->

## Examples

<!-- st WriteTool -->
WriteTool.ParCmd.ToolNo   := 1;
WriteTool.ParCmd.ToolData := GripperTool;
<!-- /st -->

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

### C++

```cpp
MC_WriteToolDataFB block;
block.ParCmd.ToolNo = 1;
auto& d = block.ParCmd.ToolData;
d.Z = 150.0F;             // TCP 150 mm in front of the flange, everything else stays 0
d.LoadNo = 1;             // load data of the gripper
client.execute(block);
```

## See also

{{fb MC_ReadToolDataFB}} · {{fb MC_WriteLoadDataFB}} ·
[Positions and coordinate systems](Concepts-PositionsAndFrames)
