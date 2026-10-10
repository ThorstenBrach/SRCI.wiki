## How it works

Reads the current position of the robot once: the Cartesian position of the TCP and the joint
positions.

- `ToolNo` / `FrameNo` choose in which tool and coordinate system the Cartesian position is given:
  `-1` = the ones the robot uses right now, `0` = flange / world, `1..254` = stored tools / frames.
- During a motion "the ones used right now" are those of the running motion; at standstill those
  of the last motion. `ToolNoReturn` / `FrameNoReturn` tell which ones were used.
- With `ProcessingMode` *continuous* the block keeps delivering new values while `Execute` is TRUE
  (`Valid` stays TRUE); set the mode to *deactivate* to end it.

For a position in **every cycle** without sending commands use
{{fb MC_ReadActualPositionCyclicFB}}.

<!-- parameters -->

## Examples

### Structured Text

```iecst
ReadPos.ParCmd.ToolNo  := -1;          // current tool
ReadPos.ParCmd.FrameNo := 0;           // world coordinates
ReadPos(Execute := ReadNow, AxesGroup := AxesGroup);
IF ( ReadPos.Done )
THEN
  Current := ReadPos.OutCmd.ActualCartesianPosition;
  ReadNow := FALSE;
END_IF
```

### Python

```python
from srci.fb import MC_ReadActualPositionFB

pos = client.execute(MC_ReadActualPositionFB()).OutCmd
tcp = pos.ActualCartesianPosition
print(f"X={tcp.X:.1f} Y={tcp.Y:.1f} Z={tcp.Z:.1f}  J1={pos.ActualJointPosition.J1:.1f}")
```

## See also

{{fb MC_ReadActualPositionCyclicFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
