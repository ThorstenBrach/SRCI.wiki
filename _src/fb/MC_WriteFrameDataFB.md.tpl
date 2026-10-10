## How it works

Writes the frame (user coordinate system) number `ParCmd.FrameNo` to the robot controller. The robot stores it permanently
and uses it from the next motion on that refers to this number; a running motion keeps the
values it started with.

- Frame 0 describes the world coordinate system relative to the robot base; changing it moves
  everything. Usually only frames 1 … 254 are written.
- To calculate a frame from taught points use `MC_CalculateFrameFB` (Extended profile).
- If the robot does not have this number, or does not allow writing it, it answers with an error.
- If synchronization is configured in the {{fb MC_RobotTaskFB}}, the PLC copy
  (`FrameData` array, in Python `client.program.frames[n]`) and the robot are kept in step; see
  [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data). Write either with this
  block or through the synchronization, not both for the same number.

<!-- parameters -->

## Examples

### Structured Text

```iecst
WriteFrame.ParCmd.FrameNo       := 1;
WriteFrame.ParCmd.FrameData := GripperFrame;
WriteFrame(Execute := Save, AxesGroup := AxesGroup);
```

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

## See also

{{fb MC_ReadFrameDataFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
