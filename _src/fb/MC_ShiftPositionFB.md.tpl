## How it works

**Lets the robot controller transform a position and returns the result** – shift, mirror or
rotate. The robot does not move; the block is a calculation in the parallel buffer (`Done` with the
result in `OutCmd.TransformedPosition`). Use the result as the target of a motion.

Typical uses: a grid of positions from one taught point (pallet, magazine), the mirrored program
for the left and the right part of a pair, a position turned with a rotary table.

{{figure add_shift_position}}

| `Mode` | `TransformationParameter_1` | `TransformationParameter_2` | Orientation |
|---|---|---|---|
| `MIRROR_AT_POINT` (default) | the point (X, Y, Z) | `NOT_USED` | mirrored |
| `MIRROR_AT_STRAIGHT_LINE` | frame that holds the line | `X_AXIS`, `Y_AXIS` or `Z_AXIS` of it | mirrored |
| `MIRROR_AT_PLANE` | frame that holds the plane | `XY_PLANE`, `XZ_PLANE` or `YZ_PLANE` of it | mirrored |
| `ROTATE_AROUND_STRAIGHT_LINE` | frame that holds the axis | `X_AXIS`, `Y_AXIS` or `Z_AXIS`; angle in `RotationAngle` [°] | rotated |
| `SHIFT_BY_VECTOR` | the vector (X, Y, Z) | `NOT_USED` – or an axis / plane: shift by the shortest vector onto it | kept |

**Parameters:**

- `Position` is given in frame `FrameNo`, the result comes in frame `TargetFrameNo` (0 = WCS for
  both). With different numbers the block also converts between the two frames.
- `TransformationParameter_1` is a frame record: `X`, `Y`, `Z` give the point, the vector or the
  origin; `Rx`, `Ry`, `Rz` the orientation of the frame whose axis or plane is used;
  `ReferenceFrame` the frame these values refer to.
- **Set `Mode`** – the default is `MIRROR_AT_POINT`, and with an empty point it mirrors at the
  origin.

**Pitfalls:** mirroring changes the orientation of the tool too; check that the robot can reach the
mirrored orientation and that the arm configuration (`Config`) of the result fits your motion. To
move by an offset without calculating the position first, use {{fb MC_MoveLinearOffsetFB}} or
{{fb MC_MoveDirectOffsetFB}}.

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

A row of five slots, 50 mm apart:

```python
from srci.fb import MC_ShiftPositionFB
from srci.types import TransformMode

slots = []
for i in range(5):
    shift = MC_ShiftPositionFB()
    shift.ParCmd.Mode = TransformMode.SHIFT_BY_VECTOR
    shift.ParCmd.Position = pick
    shift.ParCmd.TransformationParameter_1.Y = 50.0 * i
    slots.append(client.execute(shift).OutCmd.TransformedPosition)
```

Mirror at the YZ plane of frame 0 (left part → right part):

```python
from srci.fb import MC_ShiftPositionFB
from srci.types import ReferenceElement, TransformMode

mirror = MC_ShiftPositionFB()
mirror.ParCmd.Mode = TransformMode.MIRROR_AT_PLANE
mirror.ParCmd.Position = left_pos
mirror.ParCmd.TransformationParameter_2 = ReferenceElement.YZ_PLANE
right_pos = client.execute(mirror).OutCmd.TransformedPosition
```

### C++

A row of five slots, 50 mm apart:

```cpp
std::vector<RobotCartesianPosition> slots;
MC_ShiftPositionFB shift;
shift.ParCmd.Mode = TransformMode::SHIFT_BY_VECTOR;
shift.ParCmd.Position = pick;
for (int i = 0; i < 5; ++i) {
    shift.ParCmd.TransformationParameter_1.Y = 50.0F * static_cast<REAL>(i);
    slots.push_back(client.execute(shift).OutCmd.TransformedPosition);
}
```

Mirror at the YZ plane of frame 0 (left part → right part):

```cpp
MC_ShiftPositionFB mirror;
mirror.ParCmd.Mode = TransformMode::MIRROR_AT_PLANE;
mirror.ParCmd.Position = left_pos;
mirror.ParCmd.TransformationParameter_2 = ReferenceElement::YZ_PLANE;
const auto right_pos = client.execute(mirror).OutCmd.TransformedPosition;
```

## See also

{{fb MC_MoveLinearOffsetFB}} · {{fb MC_CalculateCartesianPositionFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
