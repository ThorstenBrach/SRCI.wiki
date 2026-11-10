# Commissioning

The path from a new robot to a running cell, in the order in which it works best. Each phase ends
with a check; continue only when it is fulfilled. The details of every step are on the linked
pages – this page is the thread through them.

> [!CAUTION]
> Commissioning means moving a robot whose program has never run. Work in T1 External with low
> speed, keep the enabling switch in your hand, and keep everybody out of the reach of the robot.

## 1. Before you start

- [ ] The robot controller has the **SRCI interpreter** of its vendor installed and licensed, in a
      version that matches SRCI specification V1.5.9 (major version 1).
- [ ] You have the **GSDML** (PROFINET description) of the robot controller, or the robot speaks
      SRCI over TCP/IP to a bridge.
- [ ] The PLC project has the **RobotLibrary** and the system dependent library of your platform
      (see [Getting started: TwinCAT](GettingStarted-TwinCAT) / [CODESYS](GettingStarted-CODESYS)).
- [ ] You know the **profile** of the robot (Core, Extended, Optional) and its vendor page under
      [Robot vendors](Introduction-RobotVendors).

## 2. Fieldbus

- [ ] The robot controller is configured as PROFINET IO device: station name and IP address
      exactly as in the PLC project.
- [ ] Input and output modules for the SRCI telegram are inserted; note their **total length** in
      each direction (typically 256 bytes).
- [ ] The PLC task runs with the fieldbus cycle or faster (e.g. 4 ms task, 4 or 8 ms PROFINET).
- [ ] The I/O variables of the telegram are linked, and the data are copied **consistently in one
      task cycle** (never part of the telegram in one cycle and the rest in the next).

**Check:** the device state of the robot on the fieldbus is OK, and the input bytes change when the
robot controller is running.

## 3. Robot controller

- [ ] The SRCI interpreter is started.
- [ ] The **control source** is set to *external*. Many robots allow this only in an automatic mode;
      some return to a local control source after a restart.
- [ ] The operation mode: *T1 External* for the first motions (if the robot offers it).
- [ ] The telegram length configured on the robot equals the one of the PLC.

## 4. RobotTask

- [ ] `ParCfg.Com.TelegramLengthPlcToRob` / `…RobToPlc` = the module lengths of step 2.
- [ ] `ParCfg.Com.LifeSignTimeOut`: start with 500 ms; shorter only when everything is stable.
- [ ] `ParCfg.Plc.CycleTime` = the cycle time of the PLC task.
- [ ] The arrays for tools, frames and loads are large enough for the robot
      (`TOOL_MAX`, `FRAME_MAX`, `LOAD_MAX` of the library).
- [ ] `SynchronizationModes` chosen: who is the master of tools, frames and loads (see
      [Synchronization of data](Concepts-RobotTask#synchronization-of-data)).

**Check:** `RobotTask.Initialized` and then `Synchronized` become TRUE; `UserData.RCManufacturer`,
`RCFirmwareVersion` and `RCSupportedFunctions` show the robot. If not: [Troubleshooting](Troubleshooting#the-robottask-does-not-become-initialized).

## 5. Data of the cell

- [ ] **Tools:** the TCP of every gripper or torch, measured or calculated
      ([MC_CalculateToolFB](FunctionBlocks-Calculation-MC_CalculateToolFB)). A wrong TCP makes linear motions and reorientations wrong.
- [ ] **Loads:** mass and centre of gravity of every tool and payload. The robot uses them for its
      dynamics and its collision detection – a wrong load means wrong forces and false or missed
      collision alarms.
- [ ] **Frames:** a user frame for every table, fixture or pallet ([MC_CalculateFrameFB](FunctionBlocks-Calculation-MC_CalculateFrameFB)), so
      that positions can be taught relative to it.
- [ ] Software limits and default dynamics checked ([MC_ReadRobotSWLimitsFB](FunctionBlocks-Read-MC_ReadRobotSWLimitsFB),
      [MC_ReadRobotDefaultDynamicsFB](FunctionBlocks-Read-MC_ReadRobotDefaultDynamicsFB)).

## 6. First motions (T1 External)

- [ ] GroupReset, then EnableRobot with the enabling switch: `Enabled` becomes TRUE.
- [ ] **Jog** every axis a little in both directions ([MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB), axis mode); then jog in
      the world frame and in the tool frame and check that the directions are the ones you expect.
- [ ] Read the position ([MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB)) and compare it with the robot panel.
- [ ] A first **short motion** with low speed: [MC_MoveAxesAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB) by a few degrees, then
      [MC_MoveLinearRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveLinearRelativeFB) by a few millimetres.
- [ ] **Teach** the positions of the cell: jog there, read the position, store it.

## 7. Safety and errors

- [ ] Emergency stop, guard door and enabling switch: the robot stops, the motion block shows
      `CommandInterrupted` or `Error`, nothing moves after the reset without a new command.
- [ ] After a stop: GroupReset → EnableRobot → GroupContinue (or start again from home) works as your
      program expects.
- [ ] Disconnect the fieldbus for a moment: the RobotTask reports the connection loss, the robot
      stops; after reconnecting, the cell starts again in a defined way.
- [ ] `SyncReaction`: decide what the robot does while data are not in step.

## 8. Automatic External

- [ ] Run the program step by step first (`StepMode`, or a single cycle) and watch every transition.
- [ ] Increase the override in steps; check the times and the blending.
- [ ] Run many cycles; watch the message log for warnings (e.g. command register almost full).

## 9. Document

- [ ] Note the versions: robot firmware and SRCI interpreter (`UserData.RCFirmwareVersion`,
      `RCSRCIVersion`), library version, PLC firmware.
- [ ] Keep a copy of tools, frames, loads and software limits.
- [ ] Note what is special about this robot – and share it on its
      [vendor page](Introduction-RobotVendors) if you like.

## See also

[Application example: pick and place](Guide-PickAndPlace) · [Troubleshooting](Troubleshooting) ·
[Operation modes](Concepts-OperationModes) · [RobotTask and initialization](Concepts-RobotTask)
