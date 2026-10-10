## How it works

Moves the TCP to a Cartesian target (`ParCmd.Position`) the **fastest way for the joints**
(point-to-point): all joints move at once and arrive together. The path of the TCP in space is not
a straight line – use {{fb MC_MoveLinearAbsoluteFB}} for that.

- The target is given in the frame `FrameNo` for the tool `ToolNo`.
- A Cartesian target can usually be reached with several arm poses. `ConfigMode` (shoulder,
  elbow, wrist) and `TurnMode` (turn numbers of the joints) choose which one:
  *same* as now, *free* (the robot decides) or exactly the one stored in the position.
- Speed in % of the reference values, `-1` = default of the robot; or a fixed duration with
  `MoveTime`.
- `OutCmd.Progress` and `OutCmd.RemainingDistance` show how far the motion has come.

{{figure linear_vs_joint}}

<!-- parameters -->

## Examples

### Structured Text

```iecst
MoveDirect.ParCmd.Position     := PickPos;
MoveDirect.ParCmd.FrameNo      := 1;
MoveDirect.ParCmd.ToolNo       := 1;
MoveDirect.ParCmd.VelocityRate := 50.0;
MoveDirect(Execute := GoPick, AxesGroup := AxesGroup);
```

### Python

```python
from srci.fb import MC_MoveDirectAbsoluteFB, MC_ReadActualPositionFB
from srci.types import TurnMode
import copy

target = copy.deepcopy(client.execute(MC_ReadActualPositionFB()).OutCmd.ActualCartesianPosition)
target.Z += 100.0

move = MC_MoveDirectAbsoluteFB()
move.ParCmd.Position = target
move.ParCmd.TurnMode = TurnMode.FREE
move.ParCmd.VelocityRate = 50.0
client.execute(move, timeout=60.0)
```

## Notes

- `TurnMode` starts with *use turn number* in the library; the specification names *free* as the
  default. Set it explicitly.
- JAKA accepts only `TurnMode` *free* and `ConfigMode` *same* or *free*.

## See also

{{fb MC_MoveLinearAbsoluteFB}} · {{fb MC_MoveAxesAbsoluteFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
