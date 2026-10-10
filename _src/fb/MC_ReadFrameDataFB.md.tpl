## How it works

Reads the frame (user coordinate system) number `ParCmd.FrameNo` from the robot controller. The result is in
`OutCmd.FrameData` ({{type FrameData}}); `OutCmd.FrameNoReturn` repeats the number that was read.

A frame is a coordinate system in the cell, e.g. on a table or a fixture: position X/Y/Z [mm]
and orientation Rx/Ry/Rz [°] relative to the frame `ReferenceFrame` (0 = world). Positions
of motion blocks are given in a frame (`FrameNo`), so a whole program can be moved by changing
one frame.

- Frame 0 is the world coordinate system; frames 1 … 254 are user frames.
- With `UpdateSystemData = TRUE` (default) the values are also stored in the PLC copy
  (`FrameData` array of the {{fb MC_RobotTaskFB}}, in Python `client.program.frames[n]`).
- The {{fb MC_RobotTaskFB}} reads all frames by itself during the synchronization (if configured);
  call this block when you need one value now.

<!-- parameters -->

## Examples

### Structured Text

```iecst
ReadFrame.ParCmd.FrameNo := 1;
ReadFrame(Execute := ReadNow, AxesGroup := AxesGroup);
IF ( ReadFrame.Done )
THEN
  MyFrame := ReadFrame.OutCmd.FrameData;
  ReadNow := FALSE;
END_IF
```

### Python

```python
from srci.fb import MC_ReadFrameDataFB

block = MC_ReadFrameDataFB()
block.ParCmd.FrameNo = 1
data = client.execute(block).OutCmd.FrameData
print(f"origin X={data.X} Y={data.Y} Z={data.Z}, relative to frame {data.ReferenceFrame}")
```

## See also

{{fb MC_WriteFrameDataFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames) · [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data)
