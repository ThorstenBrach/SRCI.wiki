## How it works

The robot moves the tool center point (TCP) on a **straight line** from where it is to the target
`ParCmd.Position`. The orientation of the tool changes smoothly on the way (see `OriMode`). Use it
whenever the path between start and target matters: approaching a part, moving along an edge,
inserting, gluing.

{{figure linear_vs_joint}}

The animation compares the two ways of reaching the same target. A linear motion keeps the TCP
on the line; the joints must coordinate for this, and close to a singularity or the edge of the
work space the robot may not be able to follow the line. A joint-interpolated motion
({{fb MC_MoveDirectAbsoluteFB}}) moves all joints at once from start to end angle: usually faster,
but the path in space is a curve.

**Where is the target?** `Position` is given in the coordinate system `FrameNo` (0 = world
coordinate system of the robot, 1..254 = user frames) and describes where the tool `ToolNo`
(0 = flange, 1..254 = tools) shall be. Frames and tools are stored in the robot controller, see
{{fb MC_WriteFrameDataFB}} and {{fb MC_WriteToolDataFB}}.

**How fast?** `VelocityRate`, `AccelerationRate`, `DecelerationRate` and `JerkRate` are percentages
of the reference values of the robot (see [Motion parameters](Concepts-MotionParameters)). A
negative value (default) takes the default value of the robot controller. The current speed
override ({{fb MC_ChangeSpeedOverrideFB}}) scales the result.

**Which arm configuration?** A Cartesian position can often be reached with different joint
angles (elbow up or down, wrist flipped, joints turned by 360°). `ConfigMode` and `TurnMode`
tell the robot whether to use the configuration and turn numbers in `Position`, keep the current
ones, or choose freely. See [Positions and coordinate systems](Concepts-PositionsAndFrames).

**What happens at the target?** `BlendingMode` and `BlendingParameter` decide whether the robot
stops exactly at the target or blends into the next buffered motion; `AbortingMode` whether the
motion is appended to the buffer or replaces the running motion. See
[Function block behavior](Concepts-FunctionBlockBehavior#several-motions-in-a-row-the-buffer).

{{figure blending}}

**How far is it?** While the motion is active, `OutCmd.Progress` and `OutCmd.RemainingDistance`
show how far the robot has come (if the robot controller supports these optional values).

**Corrections and actions on the way:** `Manipulation` = TRUE allows {{fb MC_MoveSuperImposedFB}}
and {{fb MC_MoveSuperImposedDynamicFB}} to shift this motion, e.g. by a sensor correction.
`EmitterID` starts or stops trigger actions while the motion runs, e.g. switch an output at a
certain point of the path ([Triggers](Concepts-Triggers)).

**One instance, one motion:** a new rising edge of `Execute` while the block is still `Busy` is
ignored, a changed target is not used (this is intended: every command gets exactly one answer). Wait for `Done`, or use one instance
per motion as in the rectangle example below.

<!-- parameters -->

## Examples

<!-- st MoveLin -->
MoveLin.ParCmd.Position            := Target;
MoveLin.ParCmd.VelocityRate        := 30.0;                       // 30 % of the reference velocity
MoveLin.ParCmd.ConfigMode.Shoulder := ArmConfigShoulder.SAME;   // keep the current configuration
MoveLin.ParCmd.ConfigMode.Elbow    := ArmConfigElbow.SAME;
MoveLin.ParCmd.ConfigMode.Wrist    := ArmConfigWrist.SAME;
MoveLin.ParCmd.TurnMode            := TurnMode.FREE;
MoveLin.ParCmd.BlendingMode        := BlendingMode.EXACT_STOP;
<!-- /st -->

### Python

```python
import copy
from srci.fb import MC_MoveLinearAbsoluteFB, MC_ReadActualPositionFB
from srci.types import ArmConfigElbow, ArmConfigShoulder, ArmConfigWrist, BlendingMode, TurnMode

position = client.execute(MC_ReadActualPositionFB()).OutCmd.ActualCartesianPosition
target = copy.deepcopy(position)
target.Z += 100.0                                       # 100 mm up

move = MC_MoveLinearAbsoluteFB()
move.ParCmd.Position = target
move.ParCmd.VelocityRate = 30.0
move.ParCmd.ConfigMode.Shoulder = ArmConfigShoulder.SAME
move.ParCmd.ConfigMode.Elbow = ArmConfigElbow.SAME
move.ParCmd.ConfigMode.Wrist = ArmConfigWrist.SAME
move.ParCmd.TurnMode = TurnMode.FREE
move.ParCmd.BlendingMode = BlendingMode.EXACT_STOP
client.execute(move, timeout=60.0)                      # returns at Done, raises on Error
```

A rectangle with blended corners: start four instances one after the other with
`client.start(...)` and `BlendingMode.MAX_CORNER_DEVIATION`, then wait for each with
`client.wait_done(...)` - see `examples/quickstart` of the Python client (the C++ client has the same example).

### C++

```cpp
MC_ReadActualPositionFB read;
RobotCartesianPosition target = client.execute(read).OutCmd.ActualCartesianPosition;
target.Z += 100.0F;                                     // 100 mm up

MC_MoveLinearAbsoluteFB move;
move.ParCmd.Position = target;
move.ParCmd.VelocityRate = 30.0F;
move.ParCmd.ConfigMode.Shoulder = ArmConfigShoulder::SAME;
move.ParCmd.ConfigMode.Elbow = ArmConfigElbow::SAME;
move.ParCmd.ConfigMode.Wrist = ArmConfigWrist::SAME;
move.ParCmd.TurnMode = TurnMode::FREE;
move.ParCmd.BlendingMode = BlendingMode::EXACT_STOP;
client.execute(move, 60.0);                             // returns at Done, throws on Error
```

## Notes

> [!WARNING]
> `ConfigMode` starts with `USE_CONFIG` for shoulder, elbow and wrist (the first value of the
> enumerations). The robot then uses the configuration bits of `Position`. If you calculate a
> target yourself and do not know its configuration, set `SAME` (keep the current one) or `FREE`.

- Robot controllers must support `ConfigMode = SAME`; `USE_CONFIG`, `FREE` and the explicit
  configurations are optional, as are several blending modes. An unsupported value is answered
  with an error of the robot controller.
- Example JAKA (firmware 1.7.1): only `TurnMode.FREE`, `ConfigMode` `SAME` or `FREE`, and only
  `BlendingMode.MAX_CORNER_DEVIATION` besides `EXACT_STOP`. See the robot specific pages.

## See also

{{fb MC_MoveDirectAbsoluteFB}} · {{fb MC_MoveLinearRelativeFB}} · {{fb MC_MoveAxesAbsoluteFB}} ·
{{fb MC_GroupStopFB}} · [Motion parameters](Concepts-MotionParameters)
