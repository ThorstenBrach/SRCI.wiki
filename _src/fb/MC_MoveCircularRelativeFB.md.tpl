## How it works

Moves the TCP on a **circular arc** like {{fb MC_MoveCircularAbsoluteFB}}, but `AuxPoint` and
`EndPoint` are **distances from the start** of the arc (the current position, or the target of
the motion before it in the buffer). The same arc can so be repeated at any place without new
taught points.

**When to use it:** for the same round contour on several parts or places – a radius at each
corner of a rectangle, a hole pattern, a circle around wherever the tool is now. Related blocks:

- {{fb MC_MoveCircularAbsoluteFB}}: points given as absolute positions.
- {{fb MC_MoveLinearRelativeFB}}: straight line by a distance.

**Circle modes:** `CircMode` sets the meaning of `AuxPoint`; the robot supports at least one mode.

{{figure am_circle_modes}}

| `CircMode` | `AuxPoint` (distance from the start) | end of the arc |
|---|---|---|
| `BORDER` (default) | a point on the arc | `EndPoint` |
| `CENTER` | the centre; `PathChoice` sets the direction, `Tolerance` [mm] the allowed radius difference | `EndPoint` |
| `CENTER_WITH_ANGLE` | the centre | `Angle` [°] in the plane `CircPlane`, direction `PathChoice`; `EndPoint` ignored |
| `RADIUS` | a vector: length = radius, perpendicular on the circle plane | `EndPoint` |

**Coordinate system of the distances:** `ReferenceType` decides it.

- `TOOL` (default): in the axes of the tool `ToolNo` at the start – "a half circle of 100 mm in the
  tool XY plane". `FrameNo` is ignored. The arc turns with the tool.
- `FRAME`: in the axes of the frame `FrameNo` – "a half circle on the table", independent of how the
  tool is turned.

**Behavior over time:** like every buffered motion block (see
[Function block behavior](Concepts-FunctionBlockBehavior)). Because the arc starts where the motion
before it ends, a chain of relative arcs and lines draws a contour piece by piece.

**Important parameters:** `OriMode` for the orientation along the arc; speed, `MoveTime`,
blending, `ConfigMode` / `TurnMode`: see [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** with `TOOL` the arc depends on the orientation of the tool at the start – a tilted
tool gives a tilted circle. For a contour on a flat part `FRAME` is usually what you mean.

<!-- parameters -->

## Examples

<!-- st Half -->
Half.ParCmd.ReferenceType := ReferenceType.FRAME;  // half circle, diameter 100 mm, in the frame
Half.ParCmd.CircMode      := CircMode.BORDER;
Half.ParCmd.AuxPoint.X    := 50.0;
Half.ParCmd.AuxPoint.Y    := 50.0;
Half.ParCmd.EndPoint.X    := 100.0;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveCircularRelativeFB
from srci.types import CircMode, ReferenceType

half = MC_MoveCircularRelativeFB()               # half circle, diameter 100 mm, in the frame
half.ParCmd.ReferenceType = ReferenceType.FRAME
half.ParCmd.CircMode = CircMode.BORDER
half.ParCmd.AuxPoint.X, half.ParCmd.AuxPoint.Y = 50.0, 50.0
half.ParCmd.EndPoint.X = 100.0
client.execute(half, timeout=60.0)
```

### C++

```cpp
MC_MoveCircularRelativeFB half;                  // half circle, diameter 100 mm, in the frame
half.ParCmd.ReferenceType = ReferenceType::FRAME;
half.ParCmd.CircMode = CircMode::BORDER;
half.ParCmd.AuxPoint.X = 50.0F;
half.ParCmd.AuxPoint.Y = 50.0F;
half.ParCmd.EndPoint.X = 100.0F;
client.execute(half, 60.0);
```

## See also

{{fb MC_MoveCircularAbsoluteFB}} · {{fb MC_MoveCircularCamFB}} · {{fb MC_MoveLinearRelativeFB}}
