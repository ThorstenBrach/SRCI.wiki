## How it works

Moves the **joints by an angle** (`ParCmd.JointDistance`: J1 … J6 [° or mm], E1 … E6) from the
current position, or from the target of the motion before it in the buffer. All joints start and
stop together.

- Useful to turn a single joint (e.g. J6 by 90° to turn a part) without knowing the absolute
  angles.
- No tool, frame, configuration or turn number is needed.
- Speed and blending as for every motion block, see [Motion parameters](Concepts-MotionParameters).

<!-- parameters -->

## Examples

### Structured Text

```iecst
Turn.ParCmd.JointDistance.J6 := 90.0;
Turn(Execute := TurnPart, AxesGroup := AxesGroup);
```

### Python

```python
from srci.fb import MC_MoveAxesRelativeFB

turn = MC_MoveAxesRelativeFB()
turn.ParCmd.JointDistance.J6 = 90.0
client.execute(turn, timeout=30.0)
```

## See also

{{fb MC_MoveAxesAbsoluteFB}} · {{fb MC_GroupJogFB}}
