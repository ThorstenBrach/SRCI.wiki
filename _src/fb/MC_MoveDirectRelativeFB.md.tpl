## How it works

Moves the TCP **by a distance** (`ParCmd.Distance`) like {{fb MC_MoveLinearRelativeFB}}, but
point-to-point: the joints move together and the path in space is a curve. Faster and always
possible, but not straight.

- The distance is counted from the current position, or from the target of the motion before it in
  the buffer.
- `ReferenceType` decides in which coordinate system the values apply:
  - `TOOL` (default): in the tool coordinate system of `ToolNo` – "move 50 mm along the tool axis".
    `FrameNo` is ignored.
  - `FRAME`: in the frame `FrameNo` – "move 50 mm up in the table frame".
- Speed, buffering, blending, `ConfigMode` / `TurnMode`: as for every motion block, see
  [Motion parameters](Concepts-MotionParameters).

{{figure linear_vs_joint}}

<!-- parameters -->

## Examples

<!-- st Away -->
Away.ParCmd.Distance.X := -200.0;                  // 200 mm back along the tool X axis
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveDirectRelativeFB

away = MC_MoveDirectRelativeFB()
away.ParCmd.Distance.X = -200.0
client.execute(away, timeout=30.0)
```

## See also

{{fb MC_MoveLinearRelativeFB}} · {{fb MC_MoveDirectAbsoluteFB}}
