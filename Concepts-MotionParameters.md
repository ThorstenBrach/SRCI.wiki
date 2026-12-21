# Motion parameters

Every motion block has the same group of parameters for speed, path and target. This chapter
explains them once; the block pages only mention what is special.

| Question | Parameters | Section |
|---|---|---|
| How fast? | `VelocityRate`, `AccelerationRate`, `DecelerationRate`, `JerkRate`, `MoveTime`, override | [Dynamics](#dynamics-rates-in-percent), [Override](#speed-override) |
| What happens to the motions before it? | `AbortingMode` (block input) | [AbortingMode](#abortingmode-append-or-replace) |
| Stop at the target or round the corner? | `BlendingMode`, `BlendingParameter` | [BlendingMode](#blendingmode-corners-without-a-stop) |
| How does the tool turn on the way? | `OriMode` | [OriMode](#orimode-how-the-orientation-changes) |
| Which tool, which coordinate system? | `ToolNo`, `FrameNo` | [Tool and frame](#tool-and-frame) |
| Which arm pose? | `ConfigMode`, `TurnMode` | [Arm configuration](#arm-configuration-and-turn-numbers) |
| Straight line or joint motion? | the choice of the block | [Cartesian or joint](#cartesian-or-joint-motion) |

The values in the table below are the start values of the library. Which of the optional values a
robot accepts differs; see the page of your robot under *Robot vendors*.

| Parameter | Start value | Meaning of the start value |
|---|---|---|
| `VelocityRate`, `AccelerationRate`, `DecelerationRate`, `JerkRate` | `-1.0` | use the default dynamics of the robot |
| `MoveTime` | `T#0S` | not used, the rates decide |
| `AbortingMode` | `BUFFER` | append to the motions already sent |
| `BlendingMode` / `BlendingParameter` | `EXACT_STOP` / `[10, 0]` | stop at the target; the 10 only matters for a blending mode |
| `OriMode` | `LINEAR_INTERPOLATED` | turn the tool evenly |
| `ToolNo` / `FrameNo` | `0` / `0` | flange / world coordinate system |
| `ConfigMode` (shoulder, elbow, wrist) | `SAME` | keep the current arm configuration |
| `TurnMode` | `FREE` | the robot chooses the turn numbers |

## Dynamics: rates in percent

The speed of a motion is not given in mm/s but as a **rate in % of a reference**. The robot plans
the motion with these values; the result is a velocity profile that accelerates, runs at constant
speed and brakes.

| Parameter | Meaning | Optional for the robot |
|---|---|---|
| `VelocityRate` | velocity in % of the reference velocity | no |
| `AccelerationRate` | acceleration in % of the reference acceleration | no |
| `DecelerationRate` | deceleration in % of the reference deceleration | yes |
| `JerkRate` | jerk (how fast the acceleration may change) in % of the reference jerk | yes |

![cb_rate_profiles](images/figures/cb_rate_profiles.svg)

The animation moves the same distance with two settings each. A lower `VelocityRate` lowers the top
speed; a lower `AccelerationRate` makes the ramps flatter; a lower `JerkRate` rounds the start and
end of every ramp. Each change makes the motion take longer – how much depends on the distance:
short motions often never reach their top speed, so the acceleration decides their duration.

**Values:**

- **Negative (start value `-1`)**: use the default rate of the robot (see below). Every negative
  value means "default".
- `0`: the smallest value the robot allows (its internal minimum).
- `0 … 100`: share of the reference, with a resolution of 0.01 %.
- **Above 100** or not a number (NaN): the block refuses the command before anything is sent
  (`ERR_VELOCITY_INVALID` `16#8401`, `ERR_ACCELERATION_INVALID` `16#8402`, `ERR_DECELERATION_INVALID`
  `16#8403`, `ERR_JERK_INVALID` `16#8404`).
- The reference is a path value for Cartesian motions (mm/s, mm/s², mm/s³ of the TCP). For joint
  motions the robot relates the rate to the limits of its axes; how exactly is up to the robot.
- `DecelerationRate` and `JerkRate` are optional. A robot that does not offer them may refuse an
  explicit value (for example JAKA: `16#8E03`, `16#8E04`); leave them at `-1` there.

### Reference and default dynamics

Two sets of values in the robot stand behind the rates:

| | Read | Write | Meaning |
|---|---|---|---|
| **Reference dynamics** | [MC_ReadRobotReferenceDynamicsFB](FunctionBlocks-Read-MC_ReadRobotReferenceDynamicsFB) | [MC_WriteRobotReferenceDynamicsFB](FunctionBlocks-Write-MC_WriteRobotReferenceDynamicsFB) | what 100 % means, in mm/s, mm/s², mm/s³ |
| **Default dynamics** | [MC_ReadRobotDefaultDynamicsFB](FunctionBlocks-Read-MC_ReadRobotDefaultDynamicsFB) | [MC_WriteRobotDefaultDynamicsFB](FunctionBlocks-Write-MC_WriteRobotDefaultDynamicsFB) | the rates [%] the robot uses when a block passes a negative rate |

Roughly, the path velocity of a Cartesian motion is

> velocity [mm/s] ≈ `VelocityReference` × rate / 100 × override / 100

with *rate* = `VelocityRate` of the block, or the default `VelocityRate` if the block passes `-1`.
Example: reference 1000 mm/s, `VelocityRate` 50 %, override 30 % → about 150 mm/s. The robot may
limit further (operation mode T1, its own monitoring, a short distance that never reaches the top
speed).

Which value to change for which purpose:

| You want to ... | Change |
|---|---|
| make one motion slower or faster | its `VelocityRate` / `AccelerationRate` |
| make all motions that use the defaults slower, for a long time | the default dynamics |
| adapt a whole program to a slower or faster process | the reference dynamics |
| slow everything down for a while (test run, operator nearby) | the [override](#speed-override) |

> [!TIP]
> The start values of `ParCmd.DynamicValues` in [MC_WriteRobotDefaultDynamicsFB](FunctionBlocks-Write-MC_WriteRobotDefaultDynamicsFB) and
> [MC_WriteRobotReferenceDynamicsFB](FunctionBlocks-Write-MC_WriteRobotReferenceDynamicsFB) are `-1.0` (do not change): a block written with only one
> value set changes only that value. `0` is a real value, the robot's internal minimum.

If the default or reference dynamics are synchronized by the [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB), the PLC copy
and the robot are compared at start-up; see
[RobotTask and initialization](Concepts-RobotTask#synchronization-of-data).

### MoveTime: a fixed duration

Instead of a velocity, a duration can be given with `MoveTime` (> 0, e.g. `T#2S`). The robot then
ignores `VelocityRate` and plans the motion so that it takes this time. It answers with an error if
the time cannot be kept, for example because it would have to move faster than allowed.

- `MoveTime` is optional for the robot. A robot without it refuses the command
  (`ERR_OPTIONAL_PARAM_TIME_NOT_SUPPORTED` `16#8E06`).
- The time is sent in milliseconds as a 16-bit number, so the longest time is 65.535 s. The library
  refuses negative times and times above 65.535 s before sending (`ERR_INVALID_PAR_CMD`, 8).
- Useful to move several robots or axes in step, or to keep a process time constant whatever the
  distance.

## Speed override

On top of all rates acts the **override** (0 … 100 %), set with [MC_ChangeSpeedOverrideFB](FunctionBlocks-BasicMove-MC_ChangeSpeedOverrideFB).
It scales the speed of every motion – like the override knob of a teach pendant – and is the right
tool for a slow test run or a "reduce speed" button.

![bm_speed_override](images/figures/bm_speed_override.svg)

- It acts on the running motion at once: the robot brakes or accelerates on its path. Path and
  target stay the same; only the time changes.
- 0 % holds the robot on its path without ending the motion.
- The override in force is reported in every cycle: `UserData.ActualOverride` [%], and the raw
  value in `AxesGroup.Cyclic.RobToPlc.Override` (0.01 % per unit: 5000 = 50 %). Show these values
  on the HMI, not the last value you sent: the
  robot can lower the override by itself, e.g. in the manual modes (info
  `INFO_OVERRIDE_DECREASED_TO_PREVENT_EXEEDING_MONITORING_VELOCITY` `16#6A07`).
- Jogging ([MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB)) has its own `Override` and is not affected.
- After start-up the robot runs with the override it reports – do not rely on it. The simulator of
  the test environment, for example, starts with 5 %.

> [!NOTE]
> The start value of `ParCmd.Override` of [MC_ChangeSpeedOverrideFB](FunctionBlocks-BasicMove-MC_ChangeSpeedOverrideFB) and of
> [MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB) is **10 %**, the default of the specification (up to library 1.5.5.0 it was
> 5 %). Set the override you want explicitly once the RobotTask is initialized.

## AbortingMode: append or replace

![aborting_modes](images/figures/aborting_modes.svg)

| `AbortingMode` | Behavior |
|---|---|
| `BUFFER` (start value) | the motion is appended. Without blending it starts when the previous one is finished (`Done`); the robot stops in between. |
| `ABORT` | the motion takes over at once. The running motion and all buffered ones end with `CommandAborted`. Use it for corrections, not for normal sequences. |

- `AbortingMode` is an input of the block, not part of `ParCmd`. Together with `SequenceFlag` the
  library derives the execution mode that is sent: `BUFFER` → `SEQUENCE_PRIMARY` (or
  `SEQUENCE_SECONDARY`), `ABORT` → `SEQUENCE_ABORT_OTHERS_PRIMARY` (or `..._SECONDARY`). The
  `ExecMode` input of a motion block is not used. See [Sequences](Concepts-Sequences).
- `ABORT` acts only on the sequence the motion is sent to.
- How the robot changes from the old motion to the new one (brake first, or turn smoothly) is up
  to the robot. Test it at low speed.

## BlendingMode: corners without a stop

With `BUFFER` and a blending mode other than `EXACT_STOP` the robot does not stop at the end point
but rounds off the corner and goes directly into the next motion. `BlendingParameter` gives the size
of the rounding; its meaning depends on the mode:

| `BlendingMode` | `BlendingParameter[0]` | `BlendingParameter[1]` | Where the robot starts to blend |
|---|---|---|---|
| `EXACT_STOP` (start value) | – | – | not at all: it stops exactly at the end point |
| `CORNER_DISTANCE` | radius [mm] | – | when it enters a sphere around the end point |
| `CORNER_DISTANCE_1R` | radius [mm] | – | when it enters the sphere; the end of the blend is chosen by the robot |
| `CORNER_DISTANCE_2R` | radius before the corner [mm] | radius after the corner [mm] | different distances before and after the corner |
| `MAX_CORNER_DEVIATION` | largest distance from the end point [mm] | – | as early as this distance allows |
| `DEFINED_VELOCITY` | velocity [% of the next motion] | – | when braking has come down to this velocity |
| `RAMP_OVERLAP` | overlap [% of the shorter ramp] | – | the next motion accelerates while this one brakes |

![cb_blending_modes](images/figures/cb_blending_modes.svg)

The first three panels are *geometric* modes: a zone around the corner decides where the path
leaves the corner. The two lanes below are modes that work on the *velocity*: the next motion
starts while the first one still brakes, and the robot's speed (black) never drops to zero.

![blending](images/figures/blending.svg)

**When does blending happen?**

- The next motion must already be in the robot's buffer when the robot reaches the blending zone.
  Start the next block right after the previous one reports `CommandBuffered` or `Active`, without
  waiting for `Done` (see [Function block behavior](Concepts-FunctionBlockBehavior#several-motions-in-a-row-the-buffer)).
- The motion buffer of the robot has its own settings in the configuration of the RobotTask
  (`ParCfg.Rob.Parameter`, see [RobotTask](Concepts-RobotTask#configuration-parcfg)): `DelayTime`
  (how long the robot waits before it starts the first motion of an empty buffer, so that more
  motions can arrive), `WaitForNrOfCmd` (how many motions it collects for blending) and
  `WaitAtBlendingZone` (FALSE: if no next motion has arrived, it moves to the end point; TRUE: it
  waits at the start of the blending zone).
- `Done` of a blended motion comes when the robot has moved on into the next motion; it does not
  mean that the end point was reached exactly. Give the last motion of a sequence `EXACT_STOP`, so
  that its `Done` really means "at the target".
- The default `BlendingParameter[0]` of 10 means 10 mm for the distance modes and 10 % for the
  velocity modes. Set it explicitly.
- `BlendingParameter` is checked by the library only for valid numbers (not NaN). Whether the size
  fits the motion is checked by the robot (`ERR_INVALID_PARAM_BLENDING_PARA` `16#8D04`).
- Every robot supports `EXACT_STOP` and at least one blending mode; an unsupported mode is refused
  (`ERR_OPTIONAL_PARAM_BLENDING_MODE_NOT_SUPPORTED` `16#8E05`). Example
  [JAKA](RobotSpecificInformation-Jaka): only `MAX_CORNER_DEVIATION`.

Details per mode: [BlendingMode](Enumerations-BlendingMode).

## OriMode: how the orientation changes

A Cartesian target has a position (X, Y, Z) and an orientation (Rx, Ry, Rz). On the way the robot
must also turn the tool from the start orientation to the target orientation. `OriMode` decides
how. It exists in the linear and circular motions and in a few others (approach, depart, pick and
place, offsets); joint-interpolated motions such as [MC_MoveDirectAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveDirectAbsoluteFB) have no
`OriMode`.

![cb_ori_modes](images/figures/cb_ori_modes.svg)

| `OriMode` | The tool ... | Typical use |
|---|---|---|
| `LINEAR_INTERPOLATED` (start value) | turns evenly from the start to the target orientation, in step with the path | most motions |
| `JOINT_INTERPOLATED` | turns by moving the wrist joints evenly; in space the turn is not even | large changes of orientation, close to the limits of the wrist |
| `FIX` | keeps its orientation during the motion | carrying a filled cup, keeping a part level |
| `PATH` | keeps its orientation relative to the path: it turns as the path turns | gluing, deburring or welding along a curve |

- On a straight line `PATH` and `FIX` look alike; the difference shows on circles and curves.
- Only `LINEAR_INTERPOLATED` is common to all robots. Others may be refused
  (`ERR_OPTIONAL_PARAM_ORI_MODE_NOT_SUPPORTED` `16#8E08`); JAKA, for example, accepts only
  `LINEAR_INTERPOLATED`.
- How the robot represents and interpolates orientations internally is its own business; the
  values above describe the visible result.

## Tool and frame

`ToolNo` chooses the tool whose tip (TCP) follows the path, `FrameNo` the coordinate system in
which the target is given:

| | `0` | `1 … 254` |
|---|---|---|
| `ToolNo` | the flange | a tool stored in the robot (`ToolData`) |
| `FrameNo` | the world coordinate system | a user frame stored in the robot (`FrameData`) |

- The block checks the number before sending: above 254 → `ERR_TOOLNO_RANGE` `16#8412` /
  `ERR_FRAMENO_RANGE` `16#8414`; above the highest index the robot reported at start-up →
  `ERR_TOOLNO_UNAVAILABLE` `16#8413` / `ERR_FRAMENO_UNAVAILABLE` `16#8415`.
- A target taught with one tool and one frame must be moved to with the same ones. The same
  numbers with another `ToolNo` or `FrameNo` are another place.
- [MC_MoveAxesAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB) has a `ToolNo` but no `FrameNo`: joint targets do not depend on a
  frame.

Details: [Positions and coordinate systems](Concepts-PositionsAndFrames).

## Arm configuration and turn numbers

A Cartesian target can often be reached with several arm poses (shoulder in front or behind,
elbow up or down, wrist flipped or not) and with joints turned by ±360°. `ConfigMode` (shoulder,
elbow, wrist) and `TurnMode` choose how the robot picks one:

| `ConfigMode.Shoulder` / `.Elbow` / `.Wrist`, `TurnMode` | Meaning |
|---|---|
| `SAME` (start value of `ConfigMode`) | keep the current configuration / turn numbers |
| `FREE` (start value of `TurnMode`) | the robot chooses (usually the shortest way) |
| `USE_CONFIG` / `USE_TURN_NUMBER` | exactly the one stored in the target position (`Position.Config`, `Position.TurnNumber`) |
| `BACK`, `FRONT` / `DOWN`, `UP` / `FLIP`, `NON_FLIP` | `ConfigMode` only: this shoulder / elbow / wrist pose, whatever is stored in the position |

For a robust program: teach positions with the robot, store them with their configuration
(read with [MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB)) and use `USE_CONFIG` / `USE_TURN_NUMBER` for critical
moves; use `SAME` for small moves near the current pose and `FREE` when any pose is fine.
Joint motions ([MC_MoveAxesAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB)) are always unambiguous.

> [!NOTE]
> The start values are the defaults of the specification: `ConfigMode` `SAME` and `TurnMode`
> `FREE`. They work for calculated positions too, which usually have no valid configuration. For a
> taught position that must be reached with exactly its arm pose, set `USE_CONFIG` /
> `USE_TURN_NUMBER` explicitly. (Up to library 1.5.7.0 the start values were `USE_CONFIG` /
> `USE_TURN_NUMBER`; programs that relied on them must now set them.)

- Robots must support `SAME`; the other values are optional (`16#8E09` for an unsupported
  `ConfigMode`, `16#8E10` for an unsupported `TurnMode`).
- Some robots accept only the same mode for shoulder, elbow and wrist
  (`ERR_CONFIG_MODES_MUST_BE_IDENTICAL` `16#8E19`).
- Example JAKA: `ConfigMode` only `SAME` or `FREE`, `TurnMode` only `FREE`.

What the configuration and the turn numbers mean is shown in
[Positions and coordinate systems](Concepts-PositionsAndFrames#arm-configuration-and-turn-numbers).

## Cartesian or joint motion

![linear_vs_joint](images/figures/linear_vs_joint.svg)

- **Linear** ([MC_MoveLinearAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveLinearAbsoluteFB)): the TCP moves on a straight line – needed for
  approaching, joining, gluing. Can fail near singularities or at the edge of the workspace.
- **Direct / PTP** ([MC_MoveDirectAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveDirectAbsoluteFB), [MC_MoveAxesAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB)): all joints move
  together; usually faster and always possible between two reachable poses, but the path in space
  is a curve. Use it for free moves away from obstacles.

## Example: a blended sequence with all parameters set

Structured Text – two corners of a contour, both motions sent at once, the second one stops at its
target. The blocks are called centrally in every cycle (see
[RobotTask and initialization](Concepts-RobotTask#rules-for-the-plc-program)).

```iecst
VAR
  Move    : ARRAY [1..2] OF MC_MoveLinearAbsoluteFB;   // one instance per motion
  Corner1 : RobotCartesianPosition;                    // taught positions
  Corner2 : RobotCartesianPosition;
  i       : INT;
  Step    : INT := 10;
END_VAR

// common settings of both motions (AbortingMode stays BUFFER)
FOR i := 1 TO 2 DO
  Move[i].ParCmd.VelocityRate        := 40.0;                  // % of the reference velocity
  Move[i].ParCmd.AccelerationRate     := 50.0;                  // %
  Move[i].ParCmd.DecelerationRate     := -1.0;                  // default of the robot
  Move[i].ParCmd.JerkRate             := -1.0;                  // default of the robot
  Move[i].ParCmd.ToolNo               := 1;                     // gripper
  Move[i].ParCmd.FrameNo              := 2;                     // table
  Move[i].ParCmd.OriMode              := OriMode.LINEAR_INTERPOLATED;
  Move[i].ParCmd.ConfigMode.Shoulder  := ArmConfigShoulder.SAME;
  Move[i].ParCmd.ConfigMode.Elbow     := ArmConfigElbow.SAME;
  Move[i].ParCmd.ConfigMode.Wrist     := ArmConfigWrist.SAME;
  Move[i].ParCmd.TurnMode             := TurnMode.SAME;
END_FOR

Move[1].ParCmd.Position             := Corner1;
Move[1].ParCmd.BlendingMode         := BlendingMode.CORNER_DISTANCE;
Move[1].ParCmd.BlendingParameter[0] := 20.0;                    // mm
Move[2].ParCmd.Position             := Corner2;
Move[2].ParCmd.BlendingMode         := BlendingMode.EXACT_STOP; // Done = at the target

CASE Step OF
  10: Move[1].Execute := TRUE;
      Step := 20;
  20: IF (( Move[1].CommandBuffered ) OR
          ( Move[1].Active          ))
      THEN
        Move[2].Execute := TRUE;                                // in time for blending
        Step := 30;
      END_IF
  30: IF ( Move[2].Done )
      THEN
        Move[1].Execute := FALSE;
        Move[2].Execute := FALSE;
        Step := 40;
      END_IF
END_CASE
```

Python – the same, plus a look at the speed that results:

```python
from srci.fb import (MC_ChangeSpeedOverrideFB, MC_MoveLinearAbsoluteFB,
                     MC_ReadRobotDefaultDynamicsFB, MC_ReadRobotReferenceDynamicsFB)
from srci.types import ArmConfigElbow, ArmConfigShoulder, ArmConfigWrist, BlendingMode, TurnMode

override = MC_ChangeSpeedOverrideFB()
override.ParCmd.Override = 30.0                       # %
client.execute(override)

ref = client.execute(MC_ReadRobotReferenceDynamicsFB()).OutCmd.DynamicValues
dflt = client.execute(MC_ReadRobotDefaultDynamicsFB()).OutCmd.DynamicValues
print(f"100 % = {ref.VelocityReference} mm/s, default rate {dflt.VelocityRate} %")
print(f"override in force: {client.program.user_data.ActualOverride} %")

def move_to(target, blend_mm):
    m = MC_MoveLinearAbsoluteFB()
    m.ParCmd.Position = target
    m.ParCmd.VelocityRate = 40.0
    m.ParCmd.ConfigMode.Shoulder = ArmConfigShoulder.SAME
    m.ParCmd.ConfigMode.Elbow = ArmConfigElbow.SAME
    m.ParCmd.ConfigMode.Wrist = ArmConfigWrist.SAME
    m.ParCmd.TurnMode = TurnMode.SAME
    if blend_mm > 0:
        m.ParCmd.BlendingMode = BlendingMode.CORNER_DISTANCE
        m.ParCmd.BlendingParameter[0] = blend_mm
    return m

first, second = move_to(corner1, 20.0), move_to(corner2, 0.0)
client.start(first)                                   # both in the buffer ...
client.start(second)
client.wait_done(first)                               # ... the robot blends the corner
client.wait_done(second)
```

C++:

```cpp
MC_ChangeSpeedOverrideFB override_speed;
override_speed.ParCmd.Override = 30.0F;                // %
client.execute(override_speed);

MC_ReadRobotReferenceDynamicsFB ref;
MC_ReadRobotDefaultDynamicsFB dflt;
client.execute(ref);
client.execute(dflt);
std::printf("100 %% = %.0f mm/s, default rate %.0f %%\n", double(ref.OutCmd.DynamicValues.VelocityReference),
            double(dflt.OutCmd.DynamicValues.VelocityRate));

auto move_to = [&](const RobotCartesianPosition& position, float blend_mm) -> MC_MoveLinearAbsoluteFB& {
    auto& m = client.create<MC_MoveLinearAbsoluteFB>();   // keeps running after start: belongs to the client
    m.ParCmd.Position = position;
    m.ParCmd.VelocityRate = 40.0F;
    m.ParCmd.ConfigMode.Shoulder = ArmConfigShoulder::SAME;
    m.ParCmd.ConfigMode.Elbow = ArmConfigElbow::SAME;
    m.ParCmd.ConfigMode.Wrist = ArmConfigWrist::SAME;
    m.ParCmd.TurnMode = TurnMode::SAME;
    if (blend_mm > 0.0F) {
        m.ParCmd.BlendingMode = BlendingMode::CORNER_DISTANCE;
        m.ParCmd.BlendingParameter[0] = blend_mm;
    }
    return m;
};

auto& first = move_to(corner1, 20.0F);
auto& second = move_to(corner2, 0.0F);
client.start(first);                                      // both in the buffer ...
client.start(second);                                     // ... before the first one ends
client.wait_done(first, 60.0);
client.wait_done(second, 60.0);
```

## Typical mistakes

| Symptom | Cause | Remedy |
|---|---|---|
| The robot moves very slowly | override still at its start value (10 %), or low default dynamics | set the override; read the default dynamics |
| The robot stops at every corner | the next motion was sent too late, or `EXACT_STOP` | start the next block before `Done`; check `BlendingMode` and `WaitForNrOfCmd` |
| Motion refused with `16#8E05`, `16#8E08`, `16#8E09`, `16#8E10` | a mode the robot does not offer | use the values listed on the vendor page |
| Robot moves to an unexpected arm pose | `FREE`, or a calculated target with `USE_CONFIG` | taught positions with `USE_CONFIG`, else `SAME` |
| Robot goes to the wrong place | other `ToolNo` / `FrameNo` than at teaching | use the same tool and frame |
| Motion refused with `ERR_INVALID_PAR_CMD` (8) | `MoveTime` above 65.535 s | keep it below; split a slow motion into several |
| After writing default dynamics everything crawls | a value was written as `0` (= minimal value) | `-1` for "unchanged"; up to library 1.5.5.0 unset values were sent as 0 |
