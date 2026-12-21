## How it works

Writes the **load data** (payload) number `ParCmd.LoadNo` to the robot controller: the mass of
gripper and part (`Mass` [kg]), the centre of gravity relative to the flange (`X`, `Y`, `Z` [mm]),
the orientation of the principal inertia axes (`Rx`, `Ry`, `Rz` [°]) and the moments of inertia
(`Ix`, `Iy`, `Iz`). The robot stores the load permanently. Motions that use a tool pointing to this
load (`ToolData.LoadNo`) are planned with the new values; a motion that is already running keeps the
values it started with.

Tool and load are measured from the flange, a frame from its `ReferenceFrame`:

{{figure fc_tool_load_frame}}

**Why it matters:** the robot controller uses the load to plan accelerations and to supervise its
drives. Too small values make the robot overshoot and can trigger the collision detection; too large
values slow it down and make it less sensitive. Typical use: one load for the empty gripper, one for
the gripper with part, and a tool or load change after picking.

- Loads can also be measured by the robot ({{fb MC_LoadMeasurementAutomaticFB}}, Optional profile).
- If the robot refuses the values (e.g. a mass above its payload), the command ends with an error.

**Range:** `LoadNo` 1 … 254 and not above the highest load number of the robot; load 0 and other
numbers are refused by the block, as are non-numeric values (NaN).

**When it is written** (`ProcessingMode`, `SequenceFlag`): `PARALLEL` (default, with `NO_SEQUENCE`)
at once; `BUFFERED` / `ABORTING` with `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE` in the sequence,
after the motions before it – e.g. switch to the heavier load right after the gripper has closed.
Other modes are refused.

**PLC copy:** when the robot has accepted the load, the block also updates the PLC copy (`LoadData[n]` of the {{fb MC_RobotTaskFB}}, in Python `client.program.loads[n]`, in C++ `client.program().loads[n]`), so PLC and robot stay in step. A refused write leaves the PLC copy unchanged. How the copy is compared with the robot at the start-up and later is set with the synchronization modes, see [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data).

How a read (also with `-1`) and a write keep the PLC copy in step – shown for tools; frames and
loads work the same way:

{{figure fc_system_data_copy}}

<!-- parameters -->

## Examples

<!-- st WriteLoad -->
WriteLoad.ParCmd.LoadNo   := 1;
WriteLoad.ParCmd.LoadData := GripperLoad;
<!-- /st -->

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

### C++

```cpp
MC_WriteLoadDataFB block;
block.ParCmd.LoadNo = 1;
auto& d = block.ParCmd.LoadData;
d.Mass = 2.5F;            // kg, gripper + part
d.Z = 80.0F;              // centre of gravity from the flange [mm]; X and Y stay 0
client.execute(block);
```

## See also

{{fb MC_ReadLoadDataFB}} · {{fb MC_WriteToolDataFB}} ·
[Positions and coordinate systems](Concepts-PositionsAndFrames)
