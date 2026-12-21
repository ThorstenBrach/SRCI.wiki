## How it works

Moves the TCP on a **straight line by a distance** (`ParCmd.Distance`: X, Y, Z [mm], Rx, Ry,
Rz [°]) instead of to an absolute target. The robot adds the distance to the start position of
the motion.

**When to use it:** for moves that are defined by a length and not by a point – lift 50 mm after
gripping, push a part 10 mm along the tool, step along a row. Related blocks:

- {{fb MC_MoveDirectRelativeFB}}: the same distance, point-to-point (faster, curved path).
- {{fb MC_MoveLinearOffsetFB}}: shift from a **reference position** instead of the start.
- {{fb MC_MoveAxesRelativeFB}}: distance in joint values.
- {{fb MC_MoveDepartLinearFB}}: move out by a distance and on to a target in one command.

{{figure am_target_modes}}

**Behavior over time:** like every buffered motion block (see
[Function block behavior](Concepts-FunctionBlockBehavior)). The start is important here: if the
block is the first motion in the buffer, the distance counts from the current position; otherwise
from the target of the motion before it. Several relative motions in a row therefore add up,
independent of where the robot is when they are sent.

**Important parameters:**

- `ReferenceType` decides the axes of the distance:
  - `TOOL` (default): along the axes of the tool `ToolNo` – "50 mm along the tool axis".
    `FrameNo` is ignored.
  - `FRAME`: along the axes of the frame `FrameNo` – "50 mm up in the table frame".
- A rotation (Rx, Ry, Rz) in `Distance` changes the orientation of the tool at the target.
- `OriMode`, `ConfigMode` / `TurnMode`, speed, `MoveTime` and blending: see
  [Motion parameters](Concepts-MotionParameters).

**Pitfalls:** for a gripper whose Z axis points into the part, "up" with `TOOL` is a negative Z.
The relative distance is not checked against the work area by the PLC – the robot rejects targets
it cannot reach.

<!-- parameters -->

## Examples

<!-- st Approach -->
Approach.ParCmd.Distance.Z    := -50.0;      // 50 mm along the tool axis
Approach.ParCmd.ReferenceType := ReferenceType.TOOL;
Approach.ParCmd.ToolNo        := 1;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveLinearRelativeFB
from srci.types import ReferenceType

up = MC_MoveLinearRelativeFB()
up.ParCmd.Distance.Z = 100.0
up.ParCmd.ReferenceType = ReferenceType.FRAME      # 100 mm up in frame FrameNo
client.execute(up, timeout=30.0)
```

### C++

```cpp
MC_MoveLinearRelativeFB up;
up.ParCmd.Distance.Z = 100.0F;
up.ParCmd.ReferenceType = ReferenceType::FRAME;     // 100 mm up in frame FrameNo
client.execute(up, 30.0);
```

## See also

{{fb MC_MoveDirectRelativeFB}} · {{fb MC_MoveLinearOffsetFB}} · {{fb MC_MoveLinearAbsoluteFB}}
