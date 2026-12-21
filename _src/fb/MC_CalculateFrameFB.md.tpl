## How it works

Calculates a **user frame from taught points** – the usual way to measure a table, a fixture or a
pallet. Teach a few points on the object with a measured tool tip, send them, and the robot
controller returns position and orientation of the new frame. The robot does not move, and the
frame is **not stored** yet: write the result with {{fb MC_WriteFrameDataFB}}.

{{figure calc_frame_three_points}}

| `Mode` | Points |
|---|---|
| `THREE_POINT_METHOD` (default) | `Origin`, `Position_X` (on the +X axis), `Position_XY` (anywhere in the XY plane, on the +Y side) |
| `FOUR_POINT_METHOD` | as above, plus `OriginShift` – for an origin the robot cannot reach, e.g. inside an object |
| `ONE_POINT_METHOD` | position and orientation of `Origin` become the frame |

With the three-point method, `Origin` → `Position_X` gives the X direction. Y is at right angles to
X, on the side where `Position_XY` lies; Z follows from X and Y (right-handed). `Position_XY` therefore
does not have to lie on the Y axis.

When to use it: whenever positions should follow an object. Teach the work positions in the new
frame; when the object is moved, measure the frame again and the positions stay valid. To convert
single positions between frames use {{fb MC_CalculateCartesianPositionFB}}.

Behaviour: an Execute block outside the sequence; it runs in parallel to the motions and ends with
`Done` (see [Function block behavior](Concepts-FunctionBlockBehavior)).

Points to watch:

- The points are given in frame `FrameNo` (usually 0 = world); the result is relative to
  `ReferenceFrame`. `OutCmd.ReferenceFrame` repeats it – copy it into `FrameData.ReferenceFrame`
  when you store the frame.
- Teach the points with a **measured tool** (TCP); errors of the tool go directly into the frame.
- Keep the points far apart. `Position_X` close to the origin, or `Position_XY` close to the X line,
  make the orientation inaccurate; the robot controller may refuse points on one line.
- Not every robot offers every method – see the vendor pages.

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
from srci.fb import MC_CalculateFrameFB, MC_WriteFrameDataFB

calc = MC_CalculateFrameFB()
calc.ParCmd.Origin, calc.ParCmd.Position_X, calc.ParCmd.Position_XY = p0, p1, p2
out = client.execute(calc).OutCmd

wr = MC_WriteFrameDataFB()
wr.ParCmd.FrameNo = 3
fd = wr.ParCmd.FrameData
fd.X, fd.Y, fd.Z = out.Position.X, out.Position.Y, out.Position.Z
fd.Rx, fd.Ry, fd.Rz = out.Position.Rx, out.Position.Ry, out.Position.Rz
fd.ReferenceFrame = out.ReferenceFrame
client.execute(wr)
```

### C++

```cpp
MC_CalculateFrameFB calc;
calc.ParCmd.Origin = p0;
calc.ParCmd.Position_X = p1;
calc.ParCmd.Position_XY = p2;
const auto& out = client.execute(calc).OutCmd;

MC_WriteFrameDataFB wr;
wr.ParCmd.FrameNo = 3;
auto& fd = wr.ParCmd.FrameData;
fd.X = out.Position.X;
fd.Y = out.Position.Y;
fd.Z = out.Position.Z;
fd.Rx = out.Position.Rx;
fd.Ry = out.Position.Ry;
fd.Rz = out.Position.Rz;
fd.ReferenceFrame = out.ReferenceFrame;
client.execute(wr);
```

## See also

{{fb MC_WriteFrameDataFB}} · {{fb MC_CalculateToolFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
