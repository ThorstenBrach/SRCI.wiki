# Positions and coordinate systems

A robot position is a set of numbers. What these numbers mean depends on three choices: joint or
Cartesian, the coordinate system (frame) and the tool. This chapter explains them, so that a
position taught today still means the same place tomorrow.

## Two kinds of positions

| | Joint position | Cartesian position |
|---|---|---|
| Type | [RobotJointPosition](Structures-RobotJointPosition) | [RobotCartesianPosition](Structures-RobotCartesianPosition) |
| Values | J1 … J6 [° or mm], external axes E1 … E6 | X, Y, Z [mm], Rx, Ry, Rz [°], `Config`, `TurnNumber`, E1 … E6 |
| Describes | the angle of every joint | where the tool tip (TCP) is and how it is oriented |
| Depends on tool and frame | no | yes |
| Unique | yes – one pose | not always – several arm poses may reach the same point |
| Used by | [MC_MoveAxesAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB), jogging the axes | linear and direct motions, most other blocks |

Which axes are used and whether they are rotary (°) or linear (mm) is in
`AxesGroup.State.RobotData` and `UserData` (`AxisJointUsed`, `AxisJointUnit`, `AxisExternalUsed`,
`AxisExternalUnit`). Values of unused axes are ignored.

**When to use which:**

- Joint positions for poses that must be exactly the same every time: home position, a safe pose
  above the cell, a pose close to the limits of the axes.
- Cartesian positions for everything that refers to a part, a fixture or a path. They can be
  shifted, calculated and given in a user frame.
- [MC_CalculateForwardKinematicFB](FunctionBlocks-Calculation-MC_CalculateForwardKinematicFB) and [MC_CalculateInverseKinematicFB](FunctionBlocks-Calculation-MC_CalculateInverseKinematicFB) convert between
  the two with the kinematics of the robot.

## Coordinate systems

```mermaid
flowchart LR
  B["Robot base"] -->|"frame 0"| W["World (WCS)"]
  W -->|"frames 1 … 254<br/>FrameData"| U["User frames<br/>table, fixture, conveyor"]
  B -.->|"joints"| F["Flange"]
  F -->|"tools 1 … 254<br/>ToolData"| T["Tool tip (TCP)"]
```

- **World** (frame 0): the reference of the cell, defined relative to the robot base. Often both
  are the same.
- **User frames** (1 … 254): coordinate systems on a table, a fixture or a pallet. Each frame is
  given relative to another frame (`FrameData.ReferenceFrame`, usually 0) with an origin `X`, `Y`,
  `Z` [mm] and an orientation `Rx`, `Ry`, `Rz` [°]. Teach positions in a user frame, and the whole
  program follows when the frame is moved.
- **Flange** (tool 0): the mounting plate of the robot.
- **Tools** (1 … 254): the tip of the gripper or torch relative to the flange (`ToolData`: `X`,
  `Y`, `Z`, `Rx`, `Ry`, `Rz`). With `ExternalTCP` = TRUE the tool stands fixed in the cell and the
  robot carries the part past it.
- **Loads** (1 … 254): mass [kg], centre of gravity and inertia of what the robot carries
  (`LoadData`); a tool points to its load with `LoadNo`. The robot needs them to plan the motion
  and to monitor its drives; wrong load data do not move the TCP, but they affect accuracy and
  monitoring.

![user_frame](images/figures/user_frame.svg)

**Rules for frames** (checked by the robot):

- Chains of frames are limited: the robot refuses a reference to a frame that already refers to
  another frame (`ERR_FRAME_REFERENCING_INVALID` `16#8C12`) and to a frame that does not exist
  (`ERR_FRAME_INVALID` `16#8C13`). Keep user frames relative to the world where you can.
- Frames that the robot moves itself, e.g. for conveyor tracking, cannot be written
  (`ERR_WRITE_DYNAMIC_FRAME` `16#8C09`).
- Writing a frame or a tool that is used by a buffered motion is reported with a warning
  (`WARN_FRAME_USED_IN_SEQUENCE` `16#7C03`, `WARN_TOOL_USED_IN_SEQUENCE` `16#7C04`); some robots do
  not allow it while the robot moves (`16#8C15`, `16#8C16`). A running motion keeps the values it
  started with.

## Tool and frame in a motion

A motion block chooses the systems with `ToolNo` and `FrameNo`: the TCP of tool `ToolNo` moves to
the position, which is given in frame `FrameNo`. The same numbers with another tool or another
frame are another place:

![cb_tool_and_frame](images/figures/cb_tool_and_frame.svg)

- **Left:** X = 120, Y = 60 in frame 0 is a point near the robot; in frame 1 it is a point on the
  table, wherever the table stands.
- **Right:** with tool 0 the flange goes to the target; with tool 1 the tip of the gripper does –
  the flange stays one tool length away.

Reading blocks such as [MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB) have `ToolNo` and `FrameNo` as `INT`: `-1`
means "the ones the robot uses right now", the outputs `ToolNoReturn` and `FrameNoReturn` tell which
ones the result refers to. Read a position with the same tool and frame you will later use to move
to it.

Jogging follows the same idea: [MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB) moves along the axes of a frame (`JOG_FRAME`)
or of the tool (`JOG_TOOL`), see the animation on its page.

## Orientation

`Rx`, `Ry`, `Rz` describe the rotation of the tool (for a frame: of the frame) relative to the
reference system, in degrees. The library defines them only as rotations around the X, Y and Z
axis; it passes the values through unchanged. In which order the robot applies the three
rotations, and whether around the fixed or the turned axes, is defined by the robot – robots
differ, see the vendor pages and the robot manual.

What follows from this in practice:

- Do not calculate orientations "by hand" for a new robot type before you know its convention.
  Check calculated orientations once with small, slow moves, or teach the orientation with the
  robot and calculate only the position (X, Y, Z).
- The same orientation can be written with different triples (e.g. Rx = 180 and Rx = −180). Do not
  compare orientations by comparing the three numbers.
- Let the robot apply rotations where possible, e.g. with [MC_MoveLinearOffsetFB](FunctionBlocks-AdvancedMove-MC_MoveLinearOffsetFB) (offset
  relative to the tool or the frame, `ReferenceType`) or the relative motions; then the convention
  does not matter to the PLC program.
- How the orientation changes on the way from start to target is chosen with `OriMode`, see
  [Motion parameters](Concepts-MotionParameters#orimode-how-the-orientation-changes).

## Arm configuration and turn numbers

Most 6-axis robots can reach a Cartesian point in up to eight arm poses – shoulder in front or
behind, elbow up or down, wrist flipped or not – and joints that can turn more than 360° can reach
the same orientation in several turns.

![cb_arm_config](images/figures/cb_arm_config.svg)

| Part of `RobotCartesianPosition` | What it stores |
|---|---|
| `Config.Shoulder` | `FRONT` or `BACK` |
| `Config.Elbow` | `UP` or `DOWN` |
| `Config.Wrist` | `FLIP` or `NON_FLIP` |
| `TurnNumber.J1Turns` … `J6Turns`, `E1Turns` | for joints that can turn more than 360°: in which turn they are |

`Config` uses the same type ([ArmConfigParameter](Structures-ArmConfigParameter)) as the `ConfigMode` of the motion blocks;
in a position only the pose values are meaningful. What exactly counts as "front" or "flip" and how
turns are counted depends on the kinematics of the robot.

`ConfigMode` and `TurnMode` of the motion blocks decide whether the robot keeps the current pose,
chooses freely or uses exactly the stored one; see
[Motion parameters](Concepts-MotionParameters#arm-configuration-and-turn-numbers).

Why it matters:

- A change of the arm pose is a large motion of the joints, even if the TCP target is close. The
  animation shows the TCP leaving the target on the way.
- A joint turned by 360° looks the same from outside, but cables and hoses on the arm are wound
  up. After several such moves a hose can tear.
- A linear motion cannot change the configuration on the way; if the target needs another pose,
  the robot refuses it or stops at a singularity.

> [!TIP]
> Read a position with [MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB) after teaching it: the result includes
> configuration and turn numbers, so a later move with `USE_CONFIG` / `USE_TURN_NUMBER` reaches
> exactly this pose.

## External axes

`E1` … `E6` in both position types are the external axes of the robot (a linear track, a turntable)
in [mm] or [°]. They are moved together with the robot by the same motion. Which of them are used is
in `AxisExternalUsed`. The short types used in the cyclic data ([RobotCartesianPositionShort](Structures-RobotCartesianPositionShort),
[RobotJointPositionShort](Structures-RobotJointPositionShort)) carry only `E1`.

## Data in PLC and robot

Tools, frames and loads are stored in the robot. The PLC (or the Python or C++ program) can keep a copy
in the arrays of the [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) (`ToolData`, `FrameData`, `LoadData`; in Python
`client.program.tools`, `frames`, `loads`, in C++ `client.program().tools`, ...). Which side is the master and when the data are compared
is set with the synchronization modes, see
[RobotTask and initialization](Concepts-RobotTask#synchronization-of-data). Single entries are read
and written with [MC_ReadToolDataFB](FunctionBlocks-Read-MC_ReadToolDataFB) / [MC_WriteToolDataFB](FunctionBlocks-Write-MC_WriteToolDataFB),
[MC_ReadFrameDataFB](FunctionBlocks-Read-MC_ReadFrameDataFB) / [MC_WriteFrameDataFB](FunctionBlocks-Write-MC_WriteFrameDataFB) and [MC_ReadLoadDataFB](FunctionBlocks-Read-MC_ReadLoadDataFB) /
[MC_WriteLoadDataFB](FunctionBlocks-Write-MC_WriteLoadDataFB). To measure a tool or a frame with the robot, see
[MC_CalculateToolFB](FunctionBlocks-Calculation-MC_CalculateToolFB) and [MC_CalculateFrameFB](FunctionBlocks-Calculation-MC_CalculateFrameFB).

## Example: a table frame and a position in it

Structured Text – write frame 2 (the table), read the current position in this frame with tool 1
and move 50 mm up in the table's Z direction:

```iecst
// 1. the table: 800 mm in front of the robot, turned by 30° around Z
WriteFrame.ParCmd.FrameNo                  := 2;
WriteFrame.ParCmd.FrameData.ReferenceFrame := 0;        // relative to the world
WriteFrame.ParCmd.FrameData.X              := 800.0;
WriteFrame.ParCmd.FrameData.Y              := 0.0;
WriteFrame.ParCmd.FrameData.Z              := 0.0;
WriteFrame.ParCmd.FrameData.Rx             := 0.0;
WriteFrame.ParCmd.FrameData.Ry             := 0.0;
WriteFrame.ParCmd.FrameData.Rz             := 30.0;

// 2. where is the gripper tip, seen from the table?
ReadPos.ParCmd.ToolNo  := 1;
ReadPos.ParCmd.FrameNo := 2;

// 3. after ReadPos.Done: the same point, 50 mm higher above the table
Target   := ReadPos.OutCmd.ActualCartesianPosition;
Target.Z := Target.Z + 50.0;
MoveLin.ParCmd.Position := Target;
MoveLin.ParCmd.ToolNo   := 1;                           // same tool ...
MoveLin.ParCmd.FrameNo  := 2;                           // ... and same frame as when reading
```

Python:

```python
import copy
from srci.fb import MC_MoveLinearAbsoluteFB, MC_ReadActualPositionFB, MC_WriteFrameDataFB
from srci.types import ArmConfigElbow, ArmConfigShoulder, ArmConfigWrist, TurnMode

frame = MC_WriteFrameDataFB()
frame.ParCmd.FrameNo = 2
d = frame.ParCmd.FrameData
d.ReferenceFrame = 0
d.X, d.Y, d.Z, d.Rx, d.Ry, d.Rz = 800.0, 0.0, 0.0, 0.0, 0.0, 30.0
client.execute(frame)

read = MC_ReadActualPositionFB()
read.ParCmd.ToolNo, read.ParCmd.FrameNo = 1, 2
pos = client.execute(read).OutCmd.ActualCartesianPosition
print(pos.X, pos.Y, pos.Z, pos.Config.Elbow, pos.TurnNumber.J6Turns)

target = copy.deepcopy(pos)
target.Z += 50.0
move = MC_MoveLinearAbsoluteFB()
move.ParCmd.Position = target
move.ParCmd.ToolNo, move.ParCmd.FrameNo = 1, 2
move.ParCmd.ConfigMode.Shoulder = ArmConfigShoulder.SAME
move.ParCmd.ConfigMode.Elbow = ArmConfigElbow.SAME
move.ParCmd.ConfigMode.Wrist = ArmConfigWrist.SAME
move.ParCmd.TurnMode = TurnMode.SAME
client.execute(move)
```

C++:

```cpp
MC_WriteFrameDataFB frame;
frame.ParCmd.FrameNo = 2;
auto& d = frame.ParCmd.FrameData;
d.ReferenceFrame = 0;                                   // relative to the world
d.X = 800.0F;
d.Rz = 30.0F;                                           // the other values stay 0
client.execute(frame);

MC_ReadActualPositionFB read;
read.ParCmd.ToolNo = 1;
read.ParCmd.FrameNo = 2;
client.execute(read);

RobotCartesianPosition above = read.OutCmd.ActualCartesianPosition;   // a copy
above.Z += 50.0F;
MC_MoveLinearAbsoluteFB up;
up.ParCmd.Position = above;
up.ParCmd.ToolNo = 1;
up.ParCmd.FrameNo = 2;
up.ParCmd.ConfigMode.Shoulder = ArmConfigShoulder::SAME;
up.ParCmd.ConfigMode.Elbow = ArmConfigElbow::SAME;
up.ParCmd.ConfigMode.Wrist = ArmConfigWrist::SAME;
up.ParCmd.TurnMode = TurnMode::SAME;
client.execute(up);
```

## Typical mistakes

| Symptom | Cause | Remedy |
|---|---|---|
| The robot goes to a point far away from the taught one | moved with another `ToolNo` or `FrameNo` than at teaching | store tool and frame with every position |
| After moving a fixture all positions are wrong | positions taught in the world frame | teach in a user frame and write only the frame again |
| A calculated orientation turns the tool the wrong way | the robot uses another rotation convention | teach the orientation, check calculations at low speed |
| The robot turns a wrist joint by a full turn | `TurnMode` `FREE` (the start value) or positions from different turns | use `USE_TURN_NUMBER` with taught positions, or `SAME` |
| The arm flips its elbow on a short move | `ConfigMode` `FREE` | `SAME`, or `USE_CONFIG` with a taught position |
| Tool data written, but the TCP is still wrong | the running motion keeps its old values, or the PLC copy overwrote the robot at the next synchronization | check the synchronization mode of the tools |
