## How it works

Moves the TCP on a **straight line by a distance** (`ParCmd.Distance`: X, Y, Z [mm], Rx, Ry, Rz [°])
instead of to an absolute target.

- If it is the first motion in the buffer, the distance is counted from the current position;
  otherwise from the target of the motion before it. Several relative motions in a row therefore add
  up, independent of where the robot is when they are sent.
- `ReferenceType` decides in which coordinate system the values apply:
  - `TOOL` (default): in the tool coordinate system of `ToolNo` – "move 50 mm along the tool axis".
    `FrameNo` is ignored.
  - `FRAME`: in the frame `FrameNo` – "move 50 mm up in the table frame".
- Speed, buffering, blending, `ConfigMode` / `TurnMode`: as for every motion block, see
  [Motion parameters](Concepts-MotionParameters).

<!-- parameters -->

## Examples

### Structured Text

```iecst
Approach.ParCmd.Distance.Z    := -50.0;               // 50 mm along the tool axis
Approach.ParCmd.ReferenceType := ReferenceType.TOOL;
Approach.ParCmd.ToolNo        := 1;
Approach(Execute := GoDown, AxesGroup := AxesGroup);
```

### Python

```python
from srci.fb import MC_MoveLinearRelativeFB
from srci.types import ReferenceType

up = MC_MoveLinearRelativeFB()
up.ParCmd.Distance.Z = 100.0
up.ParCmd.ReferenceType = ReferenceType.FRAME      # 100 mm up in frame FrameNo
client.execute(up, timeout=30.0)
```

## See also

{{fb MC_MoveDirectRelativeFB}} · {{fb MC_MoveLinearOffsetFB}} · {{fb MC_MoveLinearAbsoluteFB}}
