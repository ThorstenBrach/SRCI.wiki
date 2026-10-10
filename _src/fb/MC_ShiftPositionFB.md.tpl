## How it works

Lets the robot controller **transform a position** and returns the result; the robot does not move.

| `Mode` | `TransformationParameter_1` / `_2` |
|---|---|
| `MIRROR_AT_POINT` (default) | the point |
| `MIRROR_AT_STRAIGHT_LINE`, `ROTATE_AROUND_STRAIGHT_LINE` | frame of the line / `X_AXIS`, `Y_AXIS` or `Z_AXIS`; `RotationAngle` [°] |
| `MIRROR_AT_PLANE` | frame of the plane / `XY_PLANE`, `XZ_PLANE` or `YZ_PLANE` |
| `SHIFT_BY_VECTOR` | the vector / `NOT_USED`, or an axis or plane to shift onto |

- `Position` is given in `FrameNo`, `OutCmd.TransformedPosition` in `TargetFrameNo`.
- Mirroring and rotating also change the orientation; shifting does not.
- Typical uses: mirrored programs for left and right parts, a grid of positions from one taught
  point.

<!-- parameters -->

## Examples

<!-- st Shift -->
Shift.ParCmd.Mode := TransformMode.SHIFT_BY_VECTOR;
Shift.ParCmd.Position := PickPos;
Shift.ParCmd.TransformationParameter_1.Y := 50.0;   // next slot, 50 mm in Y
<!-- done -->
NextPick := Shift.OutCmd.TransformedPosition;
<!-- /st -->

### Python

```python
from srci.fb import MC_ShiftPositionFB
from srci.types import TransformMode

shift = MC_ShiftPositionFB()
shift.ParCmd.Mode = TransformMode.SHIFT_BY_VECTOR
shift.ParCmd.Position = pick
shift.ParCmd.TransformationParameter_1.Y = 50.0
next_pick = client.execute(shift).OutCmd.TransformedPosition
```

## See also

{{fb MC_MoveLinearOffsetFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
