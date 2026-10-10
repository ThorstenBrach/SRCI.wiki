## How it works

Calculates a **user frame** from taught points, e.g. on a table or fixture.

| `Mode` | Points |
|---|---|
| `THREE_POINT_METHOD` (default) | `Origin`, `Position_X` (on +X), `Position_XY` (anywhere in the XY plane, +Y side) |
| `FOUR_POINT_METHOD` | as above, then the origin is moved to `OriginShift` – for an origin the robot cannot reach |
| `ONE_POINT_METHOD` | position and orientation of `Origin` become the frame |

- The points are given in `FrameNo`; the result is relative to `ReferenceFrame`.
- Result in `OutCmd` (`Position`, `ReferenceFrame`); store it with {{fb MC_WriteFrameDataFB}}.
- A pure calculation on the robot controller; the robot does not move. It runs in parallel to the
  motions.

<!-- parameters -->

## Examples

<!-- st CalcFrame -->
CalcFrame.ParCmd.Mode := FrameCalculationMode.THREE_POINT_METHOD;
CalcFrame.ParCmd.Origin := P0;
CalcFrame.ParCmd.Position_X := P1;
CalcFrame.ParCmd.Position_XY := P2;
<!-- done -->
NewFrame := CalcFrame.OutCmd.Position;
<!-- /st -->

### Python

```python
from srci.fb import MC_CalculateFrameFB

calc = MC_CalculateFrameFB()
calc.ParCmd.Origin, calc.ParCmd.Position_X, calc.ParCmd.Position_XY = p0, p1, p2
frame = client.execute(calc).OutCmd.Position
```

## See also

{{fb MC_WriteFrameDataFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
