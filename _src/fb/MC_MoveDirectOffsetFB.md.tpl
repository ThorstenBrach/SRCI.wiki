## How it works

Moves point-to-point (joints together, curved path) to a position calculated from a reference
position and an offset – the fast variant of {{fb MC_MoveLinearOffsetFB}} for free moves.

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

<!-- st Above -->
Above.ParCmd.ReferencePosition := PickPos;
Above.ParCmd.Offset.Z          := -150.0;          // 150 mm above the pick position (tool Z down)
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveDirectOffsetFB

above = MC_MoveDirectOffsetFB()
above.ParCmd.ReferencePosition = pick
above.ParCmd.Offset.Z = -150.0
client.execute(above, timeout=30.0)
```

## See also

{{fb MC_MoveLinearOffsetFB}} · {{fb MC_MoveDirectAbsoluteFB}}
