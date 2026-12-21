## How it works

Reads one **load** (payload data) from the robot controller. `ParCmd.LoadNo` selects it; the
result is in `OutCmd.LoadData` ({{type LoadData}}), and `OutCmd.LoadNoReturn` tells which number
was read.

A load describes what the robot carries at the flange (gripper and part): `Mass` [kg], centre of
gravity X/Y/Z [mm] relative to the flange, orientation of the principal axes Rx/Ry/Rz [°] and the
moments of inertia Ix/Iy/Iz [kg·m²]. The robot needs it for its dynamics and for collision
detection; tools refer to it with `LoadNo`.

Tool and load are measured from the flange, a frame from its `ReferenceFrame`:

{{figure fc_tool_load_frame}}

**LoadNo – set it.** `1 … 254` = defined loads, `-1` = the load the robot uses right now
(`LoadNoReturn` then tells which one). The start value is 1; `0` cannot be read and ends with
`ERR_LOADNO_RANGE`. A number above the highest load index of the robot
ends with `ERR_LOADNO_UNAVAILABLE`.

**PLC copy.** With `UpdateSystemData = TRUE` (default) a successful read also stores the values in
the PLC copy of the loads (`LoadData` array of the {{fb MC_RobotTaskFB}}, in Python
`client.program.loads[n]`, in C++ `client.program().loads[n]`) in the element with the index `LoadNoReturn`. If the array has no such
element, the block reports the warning `WARN_SAVE_LOAD_FAILED`. The RobotTask reads the loads by
itself during the synchronization (if configured, see
[RobotTask and initialization](Concepts-RobotTask#synchronization-of-data)); use this block when
you need one load now.

How a read (also with `-1`) and a write keep the PLC copy in step – shown for tools; frames and
loads work the same way:

{{figure fc_system_data_copy}}

**When to use it.** Check that the right load is active before a fast motion or before enabling
collision detection, or read a load, adapt the mass for a heavier part and write it back with
{{fb MC_WriteLoadDataFB}}. The block has no `ProcessingMode`; it runs at once, next to the motions.

<!-- parameters -->

## Examples

<!-- st ReadLoad -->
ReadLoad.ParCmd.LoadNo := 1;
<!-- done -->
MyLoad := ReadLoad.OutCmd.LoadData;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadLoadDataFB

block = MC_ReadLoadDataFB()
block.ParCmd.LoadNo = 1
data = client.execute(block).OutCmd.LoadData
print(f"mass {data.Mass} kg, centre of gravity Z={data.Z} mm")
```

### C++

```cpp
MC_ReadLoadDataFB block;
block.ParCmd.LoadNo = 1;
const auto& data = client.execute(block).OutCmd.LoadData;
std::printf("mass %.2f kg, centre of gravity Z=%.1f mm\n", data.Mass, data.Z);
```

## See also

{{fb MC_WriteLoadDataFB}} · {{fb MC_ReadToolDataFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames) · [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data)
