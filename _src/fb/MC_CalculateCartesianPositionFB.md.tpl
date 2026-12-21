## How it works

Lets the robot controller **express a Cartesian position in another frame**. You give the
position `ParCmd.CartesianPosition` as it is seen in frame `FrameNo`; the block returns the same
point in space, seen in frame `TargetFrameNo`, in `OutCmd.CartesianPositionReturn`. The robot does
not move.

{{figure fa_frame_conversion}}

The point P does not move; only the numbers change, because frame 1 has another origin and another
direction than frame 0.

Typical tasks:

- Store a position that was taught in the world (frame 0) as a position in a user frame, so that it
  follows the fixture when the frame is measured again.
- Convert a position from a camera or a measuring device (given in its own user frame) into the
  world, e.g. to check it against a work area.
- Compare positions that were taught in different frames.

To get from **joints** to Cartesian values use {{fb MC_CalculateForwardKinematicFB}}, the other way
round {{fb MC_CalculateInverseKinematicFB}}.

Behaviour: an ordinary Execute block that is not part of the sequence – it runs in parallel to the
motions and ends with `Done` as soon as the robot controller has answered (see
[Function block behavior](Concepts-FunctionBlockBehavior)).

Points to watch:

- The calculation uses the **frame data stored in the robot controller**. Change a frame with
  {{fb MC_WriteFrameDataFB}} first, then convert.
- `FrameNo` must exist on the robot (at most the highest frame index of the robot, otherwise
  `ERR_FRAMENO_UNAVAILABLE`); `TargetFrameNo` must be 0 … 254.
- `OutCmd.TargetFrameNoReturn` repeats the frame of the result – check it before you use the
  position.

<!-- parameters -->

## Examples

<!-- st Conv -->
Conv.ParCmd.CartesianPosition := Taught;
Conv.ParCmd.FrameNo := 0;
Conv.ParCmd.TargetFrameNo := 1;
<!-- done -->
InTable := Conv.OutCmd.CartesianPositionReturn;
<!-- /st -->

### Python

```python
from srci.fb import MC_CalculateCartesianPositionFB

conv = MC_CalculateCartesianPositionFB()
conv.ParCmd.CartesianPosition = taught
conv.ParCmd.FrameNo, conv.ParCmd.TargetFrameNo = 0, 1
in_table = client.execute(conv).OutCmd.CartesianPositionReturn
```

### C++

```cpp
MC_CalculateCartesianPositionFB conv;
conv.ParCmd.CartesianPosition = taught;
conv.ParCmd.FrameNo = 0;
conv.ParCmd.TargetFrameNo = 1;
const auto in_table = client.execute(conv).OutCmd.CartesianPositionReturn;
```

## See also

{{fb MC_CalculateFrameFB}} · {{fb MC_CalculateForwardKinematicFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
