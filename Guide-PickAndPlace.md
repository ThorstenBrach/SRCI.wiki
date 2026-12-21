# Application example: pick and place

A complete robot cell from start to end: connect, switch on, move home, then pick a part at one
station and place it at another – in a loop, with pause and continue, and with a recovery after an
error. The same cell is shown in Structured Text (TwinCAT / CODESYS), in Python and in C++.

![pick_and_place](images/figures/pick_and_place.svg)

The program is a **step chain**: each step sets the inputs of one block and waits for its result.
Nothing else is needed – the blocks talk to the robot, the RobotTask keeps the connection. The
calls of the blocks and of the RobotTask are the same as in
[Getting started: TwinCAT](GettingStarted-TwinCAT); they are not repeated here.

> [!CAUTION]
> Try the program with a low speed (override 10 … 20 %) and with the enabling switch in T1 first.
> Check the taught positions and the way between them before you run it in automatic mode.

## What the cell needs

| Item | Here |
|---|---|
| Taught positions | `HomeJoints` (joints, a safe position), `PickPos`, `PlacePos` (Cartesian, in the frame of the stations) |
| Tool and frame | tool 1 = gripper (TCP between the fingers, Z pointing down), frame 0 or a table frame |
| Gripper | digital output 1 of byte 1 of the robot controller: TRUE = closed |
| Operator inputs | `StartButton`, `PauseButton`, `ResetButton` |

The approach and departure are done relative to the tool: `-100 mm` in tool Z is 100 mm above the
part, whatever the orientation of the gripper is.

## Declaration

```iecst
VAR_GLOBAL
  // taught data
  HomeJoints      : RobotJointPosition;
  PickPos         : RobotCartesianPosition;
  PlacePos        : RobotCartesianPosition;

  // operator
  StartButton     : BOOL;
  PauseButton     : BOOL;
  ResetButton     : BOOL;

  // blocks of the cell (called centrally in every cycle, before the RobotTask)
  GroupReset      : MC_GroupResetFB;
  EnableRobot     : MC_EnableRobotFB;
  GroupStop       : MC_GroupStopFB;
  GroupInterrupt  : MC_GroupInterruptFB;
  GroupContinue   : MC_GroupContinueFB;
  MoveHome        : MC_MoveAxesAbsoluteFB;
  AbovePick       : MC_MoveDirectOffsetFB;
  DownPick        : MC_MoveLinearAbsoluteFB;
  UpPick          : MC_MoveLinearRelativeFB;
  AbovePlace      : MC_MoveDirectOffsetFB;
  DownPlace       : MC_MoveLinearAbsoluteFB;
  UpPlace         : MC_MoveLinearRelativeFB;
  GripClose       : MC_WriteDigitalOutputsFB;
  GripOpen        : MC_WriteDigitalOutputsFB;

  // state of the cell
  Step            : INT;
  Wait            : TON;
  Paused          : BOOL;
  PauseOld        : BOOL;
END_VAR
```

Every motion of the cycle has its **own instance**. A block starts its command with the rising
edge of `Execute`, so an instance can only be used again after `Execute` was FALSE for one call;
own instances avoid this trap and make the chain easy to follow.

## Parameters, set once

```iecst
// approach and departure: 100 mm in tool Z, i.e. above the part
AbovePick.ParCmd.ReferencePosition  := PickPos;
AbovePick.ParCmd.Offset.Z           := -100.0;
AbovePlace.ParCmd.ReferencePosition := PlacePos;
AbovePlace.ParCmd.Offset.Z          := -100.0;
UpPick.ParCmd.Distance.Z            := -100.0;
UpPlace.ParCmd.Distance.Z           := -100.0;

// down: linear, slower
DownPick.ParCmd.Position            := PickPos;
DownPick.ParCmd.VelocityRate        := 20.0;
DownPlace.ParCmd.Position           := PlacePos;
DownPlace.ParCmd.VelocityRate       := 20.0;

// all motions with the gripper as tool
AbovePick.ParCmd.ToolNo  := 1;  DownPick.ParCmd.ToolNo  := 1;  UpPick.ParCmd.ToolNo  := 1;
AbovePlace.ParCmd.ToolNo := 1;  DownPlace.ParCmd.ToolNo := 1;  UpPlace.ParCmd.ToolNo := 1;

MoveHome.ParCmd.JointPosition := HomeJoints;
MoveHome.ParCmd.VelocityRate  := 30.0;

// gripper: only output 1 of byte 1
GripClose.ParCmd.Index[0] := 1;  GripClose.ParCmd.OutputBitmask[0] := 2#0000_0001;  GripClose.ParCmd.Values[0] := 2#0000_0001;
GripOpen.ParCmd.Index[0]  := 1;  GripOpen.ParCmd.OutputBitmask[0]  := 2#0000_0001;  GripOpen.ParCmd.Values[0]  := 2#0000_0000;
```

## The step chain

```iecst
CASE Step OF
  0:   // connected?
       IF RobotTask.Initialized AND StartButton THEN
         GroupReset.Execute := TRUE;
         Step := 1;
       END_IF

  1:   // acknowledge old errors, then switch the drives on
       IF GroupReset.Done OR GroupReset.Error THEN
         GroupReset.Execute := FALSE;
         EnableRobot.Enable := TRUE;
         Step := 2;
       END_IF

  2:   IF EnableRobot.Enabled THEN
         MoveHome.Execute := TRUE;
         Step := 10;
       ELSIF EnableRobot.Error THEN
         Step := 900;
       END_IF

  10:  // at home: open the gripper, then start the cycle
       IF MoveHome.Done THEN
         MoveHome.Execute := FALSE;
         GripOpen.Execute := TRUE;
         Step := 15;
       END_IF

  15:  IF GripOpen.Done THEN
         GripOpen.Execute  := FALSE;
         AbovePick.Execute := TRUE;
         Step := 20;
       END_IF

  20:  IF AbovePick.Done THEN
         AbovePick.Execute := FALSE;
         DownPick.Execute  := TRUE;
         Step := 30;
       END_IF

  30:  IF DownPick.Done THEN
         DownPick.Execute  := FALSE;
         GripClose.Execute := TRUE;
         Step := 40;
       END_IF

  40:  IF GripClose.Done THEN
         GripClose.Execute := FALSE;
         Step := 45;
       END_IF

  45:  Wait(IN := TRUE, PT := T#300MS);              // time to close the gripper
       IF Wait.Q THEN
         Wait(IN := FALSE);
         UpPick.Execute := TRUE;
         Step := 50;
       END_IF

  50:  IF UpPick.Done THEN
         UpPick.Execute     := FALSE;
         AbovePlace.Execute := TRUE;
         Step := 60;
       END_IF

  60:  IF AbovePlace.Done THEN
         AbovePlace.Execute := FALSE;
         DownPlace.Execute  := TRUE;
         Step := 70;
       END_IF

  70:  IF DownPlace.Done THEN
         DownPlace.Execute := FALSE;
         GripOpen.Execute  := TRUE;
         Step := 80;
       END_IF

  80:  IF GripOpen.Done THEN
         GripOpen.Execute := FALSE;
         UpPlace.Execute  := TRUE;
         Step := 90;
       END_IF

  90:  IF UpPlace.Done THEN
         UpPlace.Execute   := FALSE;
         AbovePick.Execute := TRUE;                  // next part
         Step := 20;
       END_IF

  900: // error: stop everything, reset all blocks
       GroupStop.Execute := TRUE;
       IF GroupStop.Done OR GroupStop.Error THEN
         GroupStop.Execute := FALSE;
         MoveHome.Execute   := FALSE;  GripOpen.Execute   := FALSE;  GripClose.Execute := FALSE;
         AbovePick.Execute  := FALSE;  DownPick.Execute   := FALSE;  UpPick.Execute    := FALSE;
         AbovePlace.Execute := FALSE;  DownPlace.Execute  := FALSE;  UpPlace.Execute   := FALSE;
         EnableRobot.Enable := FALSE;
         Step := 910;
       END_IF

  910: // wait for the operator, then start again from home
       IF ResetButton AND NOT EnableRobot.Busy THEN
         Step := 0;
       END_IF
END_CASE

// any block with an error ends the cycle
IF Step < 900 AND (MoveHome.Error OR AbovePick.Error OR DownPick.Error OR UpPick.Error OR
                   AbovePlace.Error OR DownPlace.Error OR UpPlace.Error OR
                   GripClose.Error OR GripOpen.Error OR
                   (EnableRobot.Enable AND EnableRobot.Error)) THEN
  Step := 900;
END_IF
```

A few details that make the chain robust:

- **One block per step, one condition per transition.** The chain never waits for two things at
  once; you always see in `Step` what the cell is doing.
- **`Execute` back to FALSE** in the step after `Done`: this resets the outputs of the block and
  prepares the next rising edge.
- **The error check runs outside the CASE**, so no step can forget it. After an error, `GroupStop`
  removes all buffered motions; the cell starts again from home, never from the middle of a
  cycle with an unknown gripper state.
- **After the drives were switched off** (error, safety, mode change) `EnableRobot.Enabled` falls.
  Step 0 acknowledges with GroupReset and switches on again.

## Pause and continue

Pausing must not lose the motion. `GroupInterrupt` stops the robot on its path and keeps all
commands; `GroupContinue` goes on where it stopped. The step chain does not notice anything – the
block that was running just takes longer.

```iecst
// rising edge of PauseButton: pause / continue in turn
IF PauseButton AND NOT PauseOld THEN
  IF NOT Paused THEN
    GroupInterrupt.Execute := TRUE;
  ELSE
    GroupContinue.Execute := TRUE;
  END_IF
END_IF
PauseOld := PauseButton;

IF GroupInterrupt.Done THEN GroupInterrupt.Execute := FALSE; Paused := TRUE;  END_IF
IF GroupContinue.Done  THEN GroupContinue.Execute  := FALSE; Paused := FALSE; END_IF
```

If the operator moves the robot away during the pause (jogging), it must return to its path with
[MC_ReturnToPrimaryFB](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB) before it can continue – see [Sequences](Concepts-Sequences).

## Faster: let the robot plan ahead

In the chain above every motion starts after the previous one is done, so the robot stops at
every point. To save cycle time, start the next motion as soon as the previous one is
`CommandBuffered` (or right away) and give the motions a blending mode: the robot then blends the
corners above the stations. Keep the stops where the gripper acts – the linear motion down to the
part ends with an exact stop. See [Motion parameters](Concepts-MotionParameters) for blending and
[Function block behavior](Concepts-FunctionBlockBehavior#several-motions-in-a-row-the-buffer) for
the buffer.

## Shorter: one block per transfer

If the robot offers it (Optional profile), [MC_MovePickPlaceLinearFB](FunctionBlocks-AdvancedMove-MC_MovePickPlaceLinearFB) or
[MC_MovePickPlaceDirectFB](FunctionBlocks-AdvancedMove-MC_MovePickPlaceDirectFB) does up – across – down in **one** command: from the current
position up by `DepartOffset`, over to the target plus `ApproachOffset`, and down to the target,
with rounded corners. The chain then needs one motion step per transfer instead of three:

```iecst
// at the pick position, gripper closed: transfer to the place position
ToPlace.ParCmd.TargetPosition      := PlacePos;
ToPlace.ParCmd.DepartOffset.Z      := -100.0;
ToPlace.ParCmd.ApproachOffset.Z    := -100.0;
ToPlace.ParCmd.AuxCornerDistance_1 := 30.0;     // round off the corners
ToPlace.ParCmd.AuxCornerDistance_2 := 30.0;
ToPlace.ParCmd.VelocityCoefficient := 0.3;      // up and down slower
ToPlace.Execute := TRUE;
```

The step chain above uses blocks of the Core and Extended profiles (offset and relative motions, digital outputs); check `RCSupportedFunctions` of your robot, see [Profiles](Concepts-Profiles).

## The same cell in Python

```python
import time

from srci.api import CommandError, SrciClient
from srci.fb import (MC_EnableRobotFB, MC_GroupResetFB, MC_GroupStopFB, MC_MoveAxesAbsoluteFB,
                     MC_MoveDirectOffsetFB, MC_MoveLinearAbsoluteFB, MC_MoveLinearRelativeFB,
                     MC_WriteDigitalOutputsFB)
from srci.transport import TcpTransport


def gripper(client, closed: bool) -> None:
    out = MC_WriteDigitalOutputsFB()
    out.ParCmd.Index[0], out.ParCmd.OutputBitmask[0] = 1, 0b1
    out.ParCmd.Values[0] = 0b1 if closed else 0b0
    client.execute(out)


def above(position, tool: int = 1):
    m = MC_MoveDirectOffsetFB()
    m.ParCmd.ReferencePosition = position
    m.ParCmd.Offset.Z = -100.0
    m.ParCmd.ToolNo = tool
    return m


def down(position, tool: int = 1):
    m = MC_MoveLinearAbsoluteFB()
    m.ParCmd.Position = position
    m.ParCmd.VelocityRate = 20.0
    m.ParCmd.ToolNo = tool
    return m


def up(tool: int = 1):
    m = MC_MoveLinearRelativeFB()
    m.ParCmd.Distance.Z = -100.0
    m.ParCmd.ToolNo = tool
    return m


def run_cell(client, home_joints, pick_pos, place_pos, cycles: int) -> None:
    client.execute(MC_GroupResetFB())
    enable = client.enable(MC_EnableRobotFB())
    try:
        home = MC_MoveAxesAbsoluteFB()
        home.ParCmd.JointPosition = home_joints
        home.ParCmd.VelocityRate = 30.0
        client.execute(home, timeout=60.0)
        gripper(client, closed=False)
        for _ in range(cycles):
            client.execute(above(pick_pos), timeout=60.0)
            client.execute(down(pick_pos), timeout=60.0)
            gripper(client, closed=True)
            time.sleep(0.3)                                  # time to close
            client.execute(up(), timeout=60.0)
            client.execute(above(place_pos), timeout=60.0)
            client.execute(down(place_pos), timeout=60.0)
            gripper(client, closed=False)
            client.execute(up(), timeout=60.0)
    except CommandError as error:
        print(f"cycle stopped: {error}")                     # ErrorID and block in the message
        client.execute(MC_GroupStopFB(), timeout=5.0, check=False)
        raise
    finally:
        client.disable(enable)


with SrciClient(TcpTransport("192.168.2.10", 5000, 256, 256)) as client:
    client.wait_initialized(timeout=15.0)
    run_cell(client, home_joints=..., pick_pos=..., place_pos=..., cycles=10)
```

`client.execute` waits for `Done` and raises `CommandError` on `Error` or `CommandAborted`, so the
script reads like the step chain without the CASE. The `finally` switches the drives off in every
case, also on Ctrl+C. For a pause in Python, run the cycle in a thread and call
[MC_GroupInterruptFB](FunctionBlocks-BasicMove-MC_GroupInterruptFB) / [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB) from the user interface.

## The same cell in C++

```cpp
#include <cstdio>
#include <exception>

#include "srci/api.hpp"
#include "srci/fb.hpp"

using namespace srci;

void gripper(SrciClient& client, bool closed) {
    MC_WriteDigitalOutputsFB out;
    out.ParCmd.Index[0] = 1;
    out.ParCmd.OutputBitmask[0] = 0b1;
    out.ParCmd.Values[0] = closed ? 0b1 : 0b0;
    client.execute(out);
}

void above(SrciClient& client, const RobotCartesianPosition& position, int tool = 1) {
    MC_MoveDirectOffsetFB m;
    m.ParCmd.ReferencePosition = position;
    m.ParCmd.Offset.Z = -100.0F;
    m.ParCmd.ToolNo = tool;
    client.execute(m, 60.0);
}

void down(SrciClient& client, const RobotCartesianPosition& position, int tool = 1) {
    MC_MoveLinearAbsoluteFB m;
    m.ParCmd.Position = position;
    m.ParCmd.VelocityRate = 20.0F;
    m.ParCmd.ToolNo = tool;
    client.execute(m, 60.0);
}

void up(SrciClient& client, int tool = 1) {
    MC_MoveLinearRelativeFB m;
    m.ParCmd.Distance.Z = -100.0F;
    m.ParCmd.ToolNo = tool;
    client.execute(m, 60.0);
}

void run_cell(SrciClient& client, const RobotJointPosition& home_joints, const RobotCartesianPosition& pick_pos,
              const RobotCartesianPosition& place_pos, int cycles) {
    client.execute<MC_GroupResetFB>();
    auto& enable = client.create<MC_EnableRobotFB>();
    client.enable(enable);
    try {
        MC_MoveAxesAbsoluteFB home;
        home.ParCmd.JointPosition = home_joints;
        home.ParCmd.VelocityRate = 30.0F;
        client.execute(home, 60.0);
        gripper(client, false);
        for (int i = 0; i < cycles; ++i) {
            above(client, pick_pos);
            down(client, pick_pos);
            gripper(client, true);
            client.idle(0.3);                                // time to close
            up(client);
            above(client, place_pos);
            down(client, place_pos);
            gripper(client, false);
            up(client);
        }
    } catch (const std::exception& error) {
        std::printf("cycle stopped: %s\n", error.what());    // ErrorID and block in the message
        client.execute<MC_GroupStopFB>(5.0, false);
        client.disable(enable);
        throw;
    }
    client.disable(enable);
}

int main() {
    RobotJointPosition home_joints;                          // fill in your taught positions
    RobotCartesianPosition pick_pos, place_pos;
    try {
        TcpTransport transport("192.168.2.10", 5000, 256, 256);
        SrciClient client(transport);
        client.wait_initialized(15.0);
        run_cell(client, home_joints, pick_pos, place_pos, 10);
    } catch (const std::exception& error) {
        std::printf("ERROR: %s\n", error.what());
        return 1;
    }
}
```

The moves are local variables: `execute` returns when the block is finished and out of the program.
Only `enable` keeps running, so it is created with `client.create`. C++ has no `finally`; the drives are
switched off in both ways out of the function. Ctrl+C ends a C++ program without this, see
[Errors and stopping](GettingStarted-Cpp#6-errors-and-stopping).

## See also

[Function block behavior](Concepts-FunctionBlockBehavior) · [Sequences](Concepts-Sequences) ·
[Troubleshooting](Troubleshooting) · [Commissioning](Guide-Commissioning)
