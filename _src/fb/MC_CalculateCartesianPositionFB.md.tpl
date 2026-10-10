## How it works

Converts a Cartesian position from one frame into another: `ParCmd.CartesianPosition` is given in
`FrameNo`, the result `OutCmd.CartesianPositionReturn` in `TargetFrameNo`.

- Useful e.g. to store a position taught in the world as position in a user frame.
- A pure calculation on the robot controller; the robot does not move. It runs in parallel to the
  motions.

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

## See also

{{fb MC_CalculateFrameFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
