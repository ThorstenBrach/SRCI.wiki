# Positions and coordinate systems

## Two kinds of positions

| | Joint position | Cartesian position |
|---|---|---|
| Type | [RobotJointPosition](Structures-RobotJointPosition) | [RobotCartesianPosition](Structures-RobotCartesianPosition) |
| Values | J1 … J6 [° or mm], external axes E1 … E6 | X, Y, Z [mm], Rx, Ry, Rz [°], configuration, turn numbers, E1 … E6 |
| Describes | the angle of every joint | where the tool tip (TCP) is and how it is oriented |
| Unique | yes – one pose | not always – several arm poses may reach the same point |
| Used by | [MC_MoveAxesAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB), jogging the axes | linear and direct motions, most other blocks |

Which axes are used and whether they are rotary (°) or linear (mm) is in
`AxesGroup.State.RobotData` (`AxisJointUsed`, `AxisJointUnit`).

## Coordinate systems

```mermaid
flowchart LR
  B["Robot base (BCS)"] -->|"frame 0"| W["World (WCS)"]
  W -->|"frames 1 … 254<br/>FrameData"| U["User frames (UCS)<br/>table, fixture, conveyor"]
  B -.->|"joints"| F["Flange"]
  F -->|"tools 1 … 254<br/>ToolData"| T["Tool tip (TCP)"]
```

- **World** (frame 0): the reference of the cell, defined relative to the robot base.
- **User frames** (1 … 254): coordinate systems on a table, a fixture or a pallet. Each frame is
  given relative to another frame (`ReferenceFrame`, usually 0). Teach positions in a user frame,
  and the whole program follows when the frame is moved.
- **Flange** (tool 0): the mounting plate of the robot.
- **Tools** (1 … 254): the tip of the gripper or torch relative to the flange. A tool can also
  stand fixed in the cell (`ExternalTCP`) while the robot carries the part.
- **Loads** (1 … 254): mass, centre of gravity and inertia of what the robot carries; a tool points
  to its load with `LoadNo`.

![user_frame](images/figures/user_frame.svg)

A motion block chooses the systems with `ToolNo` and `FrameNo`: the TCP of tool `ToolNo` moves to
the position, which is given in frame `FrameNo`. Reading blocks use `-1` for "the ones the robot
uses right now".

## Orientation

Rx, Ry, Rz describe the rotation of the tool relative to the frame in degrees (−180 … 180).
Before moving to calculated orientations on a new robot type, check them once with small, slow
moves – or teach the orientation and only calculate the position.

## Arm configuration and turn numbers

Most 6-axis robots can reach a Cartesian point in up to eight arm poses – shoulder left or right,
elbow up or down, wrist flipped or not – and with joints turned by ±360°.

| Part of the position | What it stores |
|---|---|
| `Config` (shoulder, elbow, wrist) | which arm pose |
| `TurnNumber` | for joints that can turn more than 360°: in which turn they are |

`ConfigMode` and `TurnMode` of the motion blocks decide whether the robot keeps the current pose,
chooses freely or uses exactly the stored one; see
[Motion parameters](Concepts-MotionParameters#arm-configuration-and-turn-numbers).

> [!TIP]
> Read a position with [MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB) after teaching it: the result includes
> configuration and turn numbers, so a later move with *use config* reaches exactly this pose.

## Data in PLC and robot

Tools, frames and loads are stored in the robot. The PLC (or the Python program) can keep a copy
in the arrays of the [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) (`ToolData`, `FrameData`, `LoadData`; in Python
`client.program.tools`, `frames`, `loads`). Which side is the master and when the data are compared
is set with the synchronization modes, see
[RobotTask and initialization](Concepts-RobotTask#synchronization-of-data). Single entries are read
and written with [MC_ReadToolDataFB](FunctionBlocks-Read-MC_ReadToolDataFB) / [MC_WriteToolDataFB](FunctionBlocks-Write-MC_WriteToolDataFB) and the corresponding frame
and load blocks.
