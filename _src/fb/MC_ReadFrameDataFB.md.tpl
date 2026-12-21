## How it works

Reads one **frame** (user coordinate system) from the robot controller. `ParCmd.FrameNo` selects
it; the result is in `OutCmd.FrameData` ({{type FrameData}}), and `OutCmd.FrameNoReturn` tells
which number was read.

A frame is a coordinate system in the cell, e.g. on a table or a fixture: position X/Y/Z [mm]
and orientation Rx/Ry/Rz [°] relative to the frame `ReferenceFrame` (0 = world). Positions
of motion blocks are given in a frame (`FrameNo`), so a whole program can be moved by changing
one frame.

Tool and load are measured from the flange, a frame from its `ReferenceFrame`:

{{figure fc_tool_load_frame}}

**FrameNo.** `1 … 254` = user frames (start value 1), `0` = the world coordinate system, `-1` = the
frame the robot uses right now – `FrameNoReturn` then tells which one it is. A number above the
highest frame index of the robot ends with `ERR_FRAMENO_UNAVAILABLE`, a number outside −1 … 254 with
`ERR_FRAMENO_RANGE`.

**PLC copy.** With `UpdateSystemData = TRUE` (default) a successful read also stores the values in
the PLC copy of the frames (`FrameData` array of the {{fb MC_RobotTaskFB}}, in Python
`client.program.frames[n]`, in C++ `client.program().frames[n]`) in the element with the index `FrameNoReturn` and sets its
`Available`. If the array has no such element, the block reports the warning
`WARN_SAVE_FRAME_FAILED`. The RobotTask reads the frames by itself during
the synchronization (if configured, see
[RobotTask and initialization](Concepts-RobotTask#synchronization-of-data)); use this block when
you need one frame now, e.g. after it was changed on the teach pendant.

How a read (also with `-1`) and a write keep the PLC copy in step – shown for tools; frames and
loads work the same way:

{{figure fc_system_data_copy}}

**When to use it.** Show or check a frame, copy it, or calculate a corrected frame on the PLC and
write it back with {{fb MC_WriteFrameDataFB}}. The block has no `ProcessingMode`; it runs at once,
next to the motions.

<!-- parameters -->

## Examples

<!-- st ReadFrame -->
ReadFrame.ParCmd.FrameNo := 1;
<!-- done -->
MyFrame := ReadFrame.OutCmd.FrameData;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadFrameDataFB

block = MC_ReadFrameDataFB()
block.ParCmd.FrameNo = 1
data = client.execute(block).OutCmd.FrameData
print(f"origin X={data.X} Y={data.Y} Z={data.Z}, relative to frame {data.ReferenceFrame}")
print(client.program.frames[1].Data.X)    # PLC copy, updated by the read
```

### C++

```cpp
MC_ReadFrameDataFB block;
block.ParCmd.FrameNo = 1;
const auto& data = client.execute(block).OutCmd.FrameData;
std::printf("origin X=%.1f Y=%.1f Z=%.1f, relative to frame %d\n", data.X, data.Y, data.Z, data.ReferenceFrame);
client.call([&] {                                  // PLC copy, updated by the read
    std::printf("%.1f\n", client.program().frames[1].Data.X);
});
```

## See also

{{fb MC_WriteFrameDataFB}} · {{fb MC_ReadToolDataFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames) · [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data)
