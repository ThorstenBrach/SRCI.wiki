# Motion parameters

Every motion block has the same group of parameters for speed and path. This chapter explains
them once; the block pages only mention what is special.

## Dynamics: rates in percent

The speed of a motion is not given in mm/s but as a **rate in % of a reference**:

| Parameter | Meaning |
|---|---|
| `VelocityRate` | velocity in % of the reference velocity |
| `AccelerationRate` | acceleration in % of the reference acceleration |
| `DecelerationRate` | deceleration in % of the reference deceleration (optional for the robot) |
| `JerkRate` | jerk in % of the reference jerk (optional for the robot) |

- **`-1` = use the default rate** of the robot. This is the start value of all rates.
- `0` = the smallest value the robot allows; `100` = the reference. Values above 100 % are allowed;
  the robot moves as fast as it can, without an error.
- For Cartesian motions the reference is a path velocity (mm/s, mm/s², …), for joint motions the
  maximum of each axis.

Two sets of values stand behind the rates:

| | Read | Write | Meaning |
|---|---|---|---|
| **Reference dynamics** | [MC_ReadRobotReferenceDynamicsFB](FunctionBlocks-Read-MC_ReadRobotReferenceDynamicsFB) | [MC_WriteRobotReferenceDynamicsFB](FunctionBlocks-Write-MC_WriteRobotReferenceDynamicsFB) | what 100 % means, in mm/s, mm/s², mm/s³; `-1` = no limit known |
| **Default dynamics** | [MC_ReadRobotDefaultDynamicsFB](FunctionBlocks-Read-MC_ReadRobotDefaultDynamicsFB) | [MC_WriteRobotDefaultDynamicsFB](FunctionBlocks-Write-MC_WriteRobotDefaultDynamicsFB) | the rates the robot uses when a block passes `-1` |

Instead of a velocity, a fixed duration can be given with `MoveTime` (> 0, e.g. `T#2S`): the robot
then ignores `VelocityRate` and plans the motion so that it takes this time. If that is not
possible, it answers with an error.

## Speed override

On top of all rates acts the **override** (0 … 100 %), set with
[MC_ChangeSpeedOverrideFB](FunctionBlocks-BasicMove-MC_ChangeSpeedOverrideFB). It scales the running motion at once and is the right tool for a
slow test run or a "reduce speed" button. After the connection is set up the robot starts with
5 %. Jogging has its own override.

## AbortingMode: append or replace

![aborting_modes](images/figures/aborting_modes.svg)

| `AbortingMode` | Behavior |
|---|---|
| `BUFFER` (default) | the motion is appended. Without blending it starts when the previous one is finished (`Done`); the robot stops in between. |
| `ABORT` | the motion takes over at once. The running motion and all buffered ones end with `CommandAborted`. Use it for corrections, not for normal sequences. |

## BlendingMode: corners without a stop

With `BUFFER` and a blending mode other than `EXACT_STOP` the robot does not stop at the end
point but rounds off the corner and goes directly into the next motion. `BlendingParameter`
gives the size of the rounding; its meaning depends on the mode:

| `BlendingMode` | `BlendingParameter[0]` | Path |
|---|---|---|
| `EXACT_STOP` (default) | – | stops exactly at the end point |
| `CORNER_DISTANCE` | radius of a sphere around the end point [mm] | leaves the path when entering the sphere |
| `MAX_CORNER_DEVIATION` | largest distance from the end point [mm] | rounds off as much as this distance allows |
| `DEFINED_VELOCITY` | velocity [% of the next motion] | starts blending when braking has come down to this velocity |
| `RAMP_OVERLAP` | overlap of braking and acceleration [% of the shorter ramp] | the next motion accelerates while this one brakes |

![blending](images/figures/blending.svg)

Blending only works if the next motion is already in the buffer when the robot reaches the
blending zone. Send motions early (several at a time) and use `Execute` edges without waiting for
`Done`. Robots support different sets of modes; see the page of your robot
(e.g. [JAKA](RobotSpecificInformation-Jaka): only `MAX_CORNER_DEVIATION`). Details:
[BlendingMode](Enumerations-BlendingMode).

## Tool and frame

`ToolNo` (0 = flange, 1 … 254) chooses the tool whose tip (TCP) follows the path, `FrameNo`
(0 = world, 1 … 254) the coordinate system in which the target is given. See
[Positions and coordinate systems](Concepts-PositionsAndFrames).

## Arm configuration and turn numbers

A Cartesian target can often be reached with several arm poses (elbow up or down, wrist flipped,
a joint turned by ±360°). `ConfigMode` and `TurnMode` choose how the robot picks one:

| Value | Meaning |
|---|---|
| *same* | keep the current configuration / turn numbers |
| *free* | the robot chooses (usually the shortest way) |
| *use config / use turn number* | exactly the one stored in the target position |

For a robust program: teach positions with the robot, store them with their configuration and use
*use config* for critical moves; use *free* when any pose is fine. Joint motions
([MC_MoveAxesAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB)) are always unambiguous.

> [!NOTE]
> Set `ConfigMode` and `TurnMode` explicitly. In the library they start with *use config* / *use turn
> number*, which needs a complete taught position; the specification suggests *same* / *free*.

## Cartesian or joint motion

![linear_vs_joint](images/figures/linear_vs_joint.svg)

- **Linear** ([MC_MoveLinearAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveLinearAbsoluteFB)): the TCP moves on a straight line – needed for
  approaching, joining, gluing. Can fail near singularities or at the edge of the workspace.
- **Direct / PTP** ([MC_MoveDirectAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveDirectAbsoluteFB), [MC_MoveAxesAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB)): all joints move
  together; fastest and always possible, but the path in space is a curve. Use it for free moves.
