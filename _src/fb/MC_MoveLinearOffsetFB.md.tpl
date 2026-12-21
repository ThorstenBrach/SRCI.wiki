## How it works

Moves the TCP on a **straight line** to a position that the robot calculates from a reference
position and an offset: target = `ReferencePosition` shifted by `Offset`. The PLC sends the
taught point and the shift; it does not need to calculate the target itself.

**When to use it:** a position "near" a taught point – 100 mm above a pick position, the next hole
of a row, a grid of places on a tray from one taught corner. The start position does not matter.
Related blocks:

- {{fb MC_MoveDirectOffsetFB}}: the same target, reached point-to-point (faster, curved).
- {{fb MC_MoveLinearRelativeFB}}: shift from the **current** position instead of a reference.
- {{fb MC_MoveLinearAbsoluteFB}}: the target is given directly.
- {{fb MC_MoveApproachLinearFB}}: offset point and the final straight segment in one command.

{{figure am_target_modes}}

**Behavior over time:** like every buffered motion block, see
[Function block behavior](Concepts-FunctionBlockBehavior).

**Important parameters:**

- `ReferencePosition`: absolute position in the frame `FrameNo` with the tool `ToolNo`.
- `Offset` (X, Y, Z [mm], Rx, Ry, Rz [°]): the shift; a rotation in `Offset` changes the
  orientation of the target.
- `ReferenceType` decides the axes of the shift:
  - `TOOL` (default): along the axes of the tool **at the reference position** – "100 mm back
    along the gripper axis" stays correct even when the part is tilted.
  - `FRAME`: along the axes of the frame `FrameNo` – "100 mm up in the table frame".
- `OriMode`, `ConfigMode` / `TurnMode`, speed, `MoveTime` and blending: see
  [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** with `TOOL` the direction depends on how the tool axes point – for a gripper whose Z
axis points into the part, "above" is a negative Z. Check the direction once at low speed.

<!-- parameters -->

## Examples

<!-- st Above -->
Above.ParCmd.ReferencePosition := PickPos;
Above.ParCmd.Offset.Z          := -100.0;          // 100 mm above, along the gripper axis
Above.ParCmd.ReferenceType     := ReferenceType.TOOL;
Above.ParCmd.ToolNo            := 1;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveLinearOffsetFB
from srci.types import ReferenceType

above = MC_MoveLinearOffsetFB()
above.ParCmd.ReferencePosition = pick       # taught position
above.ParCmd.Offset.Z = -100.0
above.ParCmd.ToolNo = 1
client.execute(above, timeout=30.0)

# a row of places, 40 mm apart along X of the tray frame, from one taught corner
for n in range(5):
    place = MC_MoveLinearOffsetFB()
    place.ParCmd.ReferencePosition = tray_corner
    place.ParCmd.ReferenceType = ReferenceType.FRAME
    place.ParCmd.FrameNo = 1
    place.ParCmd.Offset.X = n * 40.0
    client.execute(place, timeout=30.0)
```

### C++

```cpp
MC_MoveLinearOffsetFB above;
above.ParCmd.ReferencePosition = pick;      // taught position
above.ParCmd.Offset.Z = -100.0F;
above.ParCmd.ToolNo = 1;
client.execute(above, 30.0);

// a row of places, 40 mm apart along X of the tray frame, from one taught corner
for (int n = 0; n < 5; ++n) {
    MC_MoveLinearOffsetFB place;
    place.ParCmd.ReferencePosition = tray_corner;
    place.ParCmd.ReferenceType = ReferenceType::FRAME;
    place.ParCmd.FrameNo = 1;
    place.ParCmd.Offset.X = static_cast<REAL>(n) * 40.0F;
    client.execute(place, 30.0);
}
```

## See also

{{fb MC_MoveDirectOffsetFB}} · {{fb MC_MoveLinearRelativeFB}} · [Positions and frames](Concepts-PositionsAndFrames)
