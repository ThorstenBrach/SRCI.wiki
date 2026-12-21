## How it works

Writes the **frame** (user coordinate system) number `ParCmd.FrameNo` to the robot controller: its
origin (`X`, `Y`, `Z` [mm]) and orientation (`Rx`, `Ry`, `Rz` [°]) relative to the frame given in
`ReferenceFrame`. The robot stores the frame permanently. Every motion whose positions refer to this
`FrameNo` then uses the new values; a motion that is already running keeps the values it started
with.

**When to use it:** when a fixture, a pallet or a conveyor table has moved. Positions taught in the
frame stay the same – only the frame is written again, and the robot reaches the same points on the
moved part:

{{figure user_frame}}

**The data:**

- `ReferenceFrame` is the frame the values are relative to – usually 0 (world). Values 0 … 254.
- Frame 0 describes the world coordinate system relative to the robot base; changing it moves
  everything. Usually only frames 1 … 254 are written.
- To calculate a frame from taught points use {{fb MC_CalculateFrameFB}} and write the result
  with this block.

**Range:** `FrameNo` 0 … 254 and not above the highest frame number of the robot; the block refuses
other numbers and non-numeric values (NaN). If the robot does not allow writing a frame, it answers
with an error.

**When it is written** (`ProcessingMode`, `SequenceFlag`): `PARALLEL` (default, with `NO_SEQUENCE`)
at once; `BUFFERED` / `ABORTING` with `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE` in the sequence,
after the motions before it. Other modes are refused.

**PLC copy:** when the robot has accepted the frame, the block also updates the PLC copy (`FrameData[n]` of the {{fb MC_RobotTaskFB}}, in Python `client.program.frames[n]`, in C++ `client.program().frames[n]`), so PLC and robot stay in step. A refused write leaves the PLC copy unchanged. How the copy is compared with the robot at the start-up and later is set with the synchronization modes, see [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data).

<!-- parameters -->

## Examples

<!-- st WriteFrame -->
WriteFrame.ParCmd.FrameNo   := 1;
WriteFrame.ParCmd.FrameData := TableFrame;
<!-- /st -->

### Python

```python
from srci.fb import MC_WriteFrameDataFB

block = MC_WriteFrameDataFB()
block.ParCmd.FrameNo = 1
d = block.ParCmd.FrameData
d.ReferenceFrame = 0                    # relative to the world
d.X, d.Y, d.Z = 400.0, -200.0, 50.0     # corner of the table
d.Rx, d.Ry, d.Rz = 0.0, 0.0, 90.0
client.execute(block)
```

### C++

```cpp
MC_WriteFrameDataFB block;
block.ParCmd.FrameNo = 1;
auto& d = block.ParCmd.FrameData;
d.ReferenceFrame = 0;     // relative to the world
d.X = 400.0F;             // corner of the table
d.Y = -200.0F;
d.Z = 50.0F;
d.Rz = 90.0F;             // Rx and Ry stay 0
client.execute(block);
```

## See also

{{fb MC_ReadFrameDataFB}} · {{fb MC_CalculateFrameFB}} ·
[Positions and coordinate systems](Concepts-PositionsAndFrames)
