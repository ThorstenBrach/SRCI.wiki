## How it works

Moves the TCP on a **straight line** to a position that is calculated by the robot from a
reference position and an offset. The PLC does not need to calculate the target.

- Target = `ReferencePosition` shifted by `Offset` (X, Y, Z [mm], Rx, Ry, Rz [°]).
- `ReferenceType` decides in which coordinate system the offset applies:
  - `TOOL` (default): along the axes of the tool **at the reference position** – e.g. "100 mm above the
    pick position along the gripper axis".
  - `FRAME`: along the axes of the frame `FrameNo`.
- Typical use: approach and depart positions, or a grid of positions from one taught point.
- Speed, buffering, blending, `ConfigMode` / `TurnMode`: as for every motion block, see
  [Motion parameters](Concepts-MotionParameters).

<!-- parameters -->

## Examples

### Structured Text

```iecst
// 100 mm above the pick position, along the gripper axis
Above.ParCmd.ReferencePosition := PickPos;
Above.ParCmd.Offset.Z          := -100.0;
Above.ParCmd.ReferenceType     := ReferenceType.TOOL;
Above.ParCmd.ToolNo            := 1;
Above(Execute := GoAbove, AxesGroup := AxesGroup);
```

### Python

```python
from srci.fb import MC_MoveLinearOffsetFB

above = MC_MoveLinearOffsetFB()
above.ParCmd.ReferencePosition = pick       # taught position
above.ParCmd.Offset.Z = -100.0
above.ParCmd.ToolNo = 1
client.execute(above, timeout=30.0)
```

## See also

{{fb MC_MoveDirectOffsetFB}} · {{fb MC_MoveLinearRelativeFB}}
