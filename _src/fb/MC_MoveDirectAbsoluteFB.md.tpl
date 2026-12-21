## How it works

MoveDirectAbsolute moves the TCP to a **Cartesian target** (`ParCmd.Position`) the **fastest way
for the joints** (point-to-point): the robot calculates the joint angles of the target, and all
joints move at once and arrive together. The path of the TCP in space is a curve, not a straight
line.

{{figure linear_vs_joint}}

**When to use it:** for transfer motions in free space – from one station to the next, to an
approach point above a part – where the shape of the path does not matter and cycle time does.
Use {{fb MC_MoveLinearAbsoluteFB}} when the TCP must follow a straight line (approach, insert,
glue), {{fb MC_MoveAxesAbsoluteFB}} when the target is given as joint angles, and
{{fb MC_MoveDirectRelativeFB}} for a target relative to the current position. Make sure the curved
path is free of obstacles: it is not obvious from the start and target alone.

**Important parameters:**

- `Position` is given in the frame `FrameNo` (0 = world coordinate system) for the tool `ToolNo`
  (0 = flange). Both must exist on the robot controller.
- `ConfigMode` (shoulder, elbow, wrist) and `TurnMode` (turn numbers of the joints) choose which of
  the possible arm poses is used for the target: *same* as now, *free* (the robot decides) or
  exactly the one stored in `Position`. With a joint motion this choice decides how far the joints
  turn – see [Positions and coordinate systems](Concepts-PositionsAndFrames).
- Speed: rates in % of the reference values, negative (default) = default of the robot; or a fixed
  duration with `MoveTime`. See [Motion parameters](Concepts-MotionParameters).
- `BlendingMode` / `BlendingParameter`, `AbortingMode` / `SequenceFlag`: as for every motion block,
  see [Function block behavior](Concepts-FunctionBlockBehavior#several-motions-in-a-row-the-buffer).
- `Manipulation` (allow {{fb MC_MoveSuperImposedFB}}) and `EmitterID` ([Triggers](Concepts-Triggers)).
- `OutCmd.Progress` [%] and `OutCmd.RemainingDistance` [mm] show how far the motion has come (-1 if
  the robot controller does not report them).

**Behavior over time:** `CommandBuffered` – `Active` – `Done`. A new rising edge of `Execute` while
the block is still `Busy` is ignored, a changed target is not used (this is intended: every command gets exactly one answer). Wait for
the end or use a second instance.

<!-- parameters -->

## Examples

<!-- st MoveDirect -->
MoveDirect.ParCmd.Position     := PickPos;
MoveDirect.ParCmd.FrameNo      := 1;
MoveDirect.ParCmd.ToolNo       := 1;
MoveDirect.ParCmd.VelocityRate := 50.0;
<!-- /st -->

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

### C++

```cpp
MC_ReadActualPositionFB read;
RobotCartesianPosition target = client.execute(read).OutCmd.ActualCartesianPosition;
target.Z += 100.0F;

MC_MoveDirectAbsoluteFB move;
move.ParCmd.Position = target;
move.ParCmd.TurnMode = TurnMode::FREE;
move.ParCmd.VelocityRate = 50.0F;
client.execute(move, 60.0);
```

## Notes

- `TurnMode` starts with *use turn number* in the library; the specification names *free* as the
  default. Set it explicitly.
- JAKA accepts only `TurnMode` *free* and `ConfigMode` *same* or *free*.

## See also

{{fb MC_MoveLinearAbsoluteFB}} · {{fb MC_MoveAxesAbsoluteFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
