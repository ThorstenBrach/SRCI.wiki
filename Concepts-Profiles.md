# Profiles

Not every robot can do everything. The SRCI specification therefore groups the functions into
**profiles**. A robot vendor states which profile its interpreter supports, and the robot reports
at every start-up which functions it really offers. The library uses this list to refuse commands
that the robot cannot execute, before anything is sent.

## Three profiles

| Profile | Meaning | Functions |
|---|---|---|
| **Core** | The minimum every SRCI robot supports: initialization, enabling, the basic motions (axes, direct, linear), jogging, stopping, interrupting and continuing, reading and writing tools, frames, loads and dynamics, messages and server logs. A program that uses only Core functions runs on every SRCI robot. | 33 |
| **Extended** | Everything of Core plus relative, offset and circular motions, cam motions, digital I/O and registers, triggers and wait times, system variables, kinematic calculations, `ShiftPosition` and subprograms. | 37 |
| **Optional** | Single functions a vendor may offer in addition: work areas, approach / depart and pick-and-place motions, hard-stop search, conveyor tracking, force control, splines, superimposed motions, analog I/O, measuring inputs, brake test, free drive, safe referencing and more. | 50 |

The profiles build on each other: an *Extended* robot also offers all of Core. *Optional* functions
are chosen one by one - a robot can offer, for example, Core plus work areas and force control.
The full lists are at the [end of this page](#core).

A robot that claims a profile does not necessarily offer **every parameter value** of its
functions. Within a supported function, single parameters or values can be optional (column *M/O*
of the parameter tables on the block pages); the robot refuses those with an error of the range
`16#8Exx`, for example `16#8E05` (blending mode not supported) or `16#8E10` (TurnMode not
supported).

## How the library knows what the robot can do

During the start-up the RobotTask runs [MC_ReadRobotDataFB](FunctionBlocks-Read-MC_ReadRobotDataFB). Its answer contains, besides
vendor, firmware and axes, a bit list with one bit per function: `RCSupportedFunctions`
([RCSupportedFunctions](Structures-RCSupportedFunctions)). The library keeps it in
`AxesGroup.State.RobotData.RCSupportedFunctions` and copies it to
`UserData.RCSupportedFunctions` in every cycle.

![ca_profile_check](images/figures/ca_profile_check.svg)

- **Before** the robot data are read, only the three functions of the start-up itself are marked
  as supported: `ReadRobotData`, `ExchangeConfiguration` and `ReadMessages`. All other blocks end
  with `ERR_COMMANDS_NOT_ENABLED` anyway until the RobotTask is `Initialized`.
- **After** `Initialized`, the list is fixed until the next start-up. If the robot is
  reconfigured or gets a new firmware, restart the RobotTask (`Enable` FALSE → TRUE) to read it
  again.

## What happens when a function is not supported

Every block checks its bit at the rising edge of `Execute` or `Enable`, before it builds its
command:

| Bit | Reaction of the block |
|---|---|
| TRUE | the command is entered and sent; the robot decides about the parameters |
| FALSE | `Error` = TRUE, `ErrorID` = `5` (`ERR_FUNCTION_NOT_SUPPORTED`), `ErrorAddTxt` = block type and `Name`. Nothing is sent, the robot does not notice anything. A `CMD` message goes to the [message buffer](Concepts-Diagnostics#the-message-buffer) |

The check is a protection for your program: a command the robot does not know would otherwise be
refused by the robot after a round trip, or - with a faulty robot - behave in an undefined way.

A few blocks have no bit in the list and are always sent:

| Block | Why |
|---|---|
| [MC_ReadRobotDataFB](FunctionBlocks-Read-MC_ReadRobotDataFB), [MC_ExchangeConfigurationFB](FunctionBlocks-Additional-MC_ExchangeConfigurationFB), [MC_ReadMessagesFB](FunctionBlocks-Read-MC_ReadMessagesFB) | part of the start-up, every robot must offer them |
| [MC_CreateServerLogFB](FunctionBlocks-General-MC_CreateServerLogFB), [MC_ReadServerLogFB](FunctionBlocks-General-MC_ReadServerLogFB) | Core functions without a bit; the robot answers with an error if it does not support them |
| [MC_SafeReferencingFB](FunctionBlocks-Additional-MC_SafeReferencingFB), [MC_ReadSafeReferencePositionFB](FunctionBlocks-Additional-MC_ReadSafeReferencePositionFB) | newer optional functions without a bit; the robot decides |

The [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) itself is not a command and has no bit.

## Checking a robot

Before you plan a cell, find out what the robot offers:

1. **Vendor page.** The page of your robot under *Robot vendors* lists the profile, the functions
   and the known limits that were found in practice.
2. **Read the list.** Connect the robot, wait for `Initialized`, and look at
   `UserData.RCSupportedFunctions` in the online view, or list it in Python:

   ```python
   client.wait_initialized(timeout=15.0)
   f = client.program.axes_group.State.RobotData.RCSupportedFunctions
   names = [x.name for x in type(f)._IEC_FIELDS_ if not x.name.startswith(("Byte", "Reserved"))]
   print("supported:    ", [n for n in names if getattr(f, n)])
   print("not supported:", [n for n in names if not getattr(f, n)])
   ```

3. **Compare with the profile tables** below: a robot with the Core profile must have all Core
   bits set (the start-up functions and the server logs have no bit).
4. **Try the parameter values you need.** A supported function can still refuse single values
   (`16#8Exx`). Test the blending modes, `TurnMode`, dynamics values and so on that your program
   uses, once, before you rely on them.

Robots differ, also between firmware versions of one vendor. Some firmware versions report too
few bits, or none at all, although the robot executes the commands; the library then refuses
these commands. The page of the robot describes such cases and how to deal with them.

## Programs for several robot types

If one PLC program shall run with different robots, ask the list before you use a function that
is not in Core, and choose an alternative:

```iecst
// circle if the robot offers it, otherwise two linear motions
IF AxesGroup.State.RobotData.RCSupportedFunctions.MoveCircularAbsolute THEN
  Step := 100;   // MC_MoveCircularAbsoluteFB
ELSE
  Step := 200;   // two MC_MoveLinearAbsoluteFB
END_IF
```

```python
if client.program.user_data.RCSupportedFunctions.MoveCircularAbsolute:
    ...   # MC_MoveCircularAbsoluteFB
else:
    ...   # two MC_MoveLinearAbsoluteFB
```

Do this after `Initialized`; before, the bits are still FALSE.

## Typical mistakes

| Mistake | Effect | Remedy |
|---|---|---|
| evaluating `RCSupportedFunctions` before `Initialized` | all functions seem unsupported | wait for `Initialized` |
| assuming that a supported function accepts every value | the robot refuses with `16#8Exx` | test the values you need; see the vendor page |
| a program written for one robot is used on another | `ERR_FUNCTION_NOT_SUPPORTED` (5) in the middle of the cycle | stay with Core functions, or check the bits as shown above |
| reading `ERR_FUNCTION_NOT_SUPPORTED` as a robot error | searching on the robot side | the library refused the command; nothing reached the robot |

## Functions per profile

The tables list every function of the specification, the block of the library that implements it,
and what it does. Functions marked *not in the library yet* have no block so far.

<a id="core"></a>

## Core

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Function&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Block&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Description&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| RobotTask | [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) | Runs the interface: exchanges the telegrams with the robot controller, initializes and synchronizes the connection; called once per cycle. |
| ReadRobotData | [MC_ReadRobotDataFB](FunctionBlocks-Read-MC_ReadRobotDataFB) | Reads the fixed data of the robot: vendor, controller, axes, cycle time and the supported functions; used by the RobotTask. |
| EnableRobot | [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB) | Switches the drives of the robot on and keeps them on while the block is enabled. |
| GroupReset | [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB) | Acknowledges the pending errors of the robot controller and of the library. |
| ReadActualPosition | [MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB) | Reads the current position once: Cartesian with configuration and turns, and the joint values. |
| ReadActualPositionCyclic | [MC_ReadActualPositionCyclicFB](FunctionBlocks-Read-MC_ReadActualPositionCyclicFB) | Provides the current position of the robot in every cycle from the cyclic data of the telegram. |
| ExchangeConfiguration | [MC_ExchangeConfigurationFB](FunctionBlocks-Additional-MC_ExchangeConfigurationFB) | Exchanges the basic configuration between PLC and robot controller during the start of the interface; used by the RobotTask. |
| SetSequence | [MC_SetSequenceFB](FunctionBlocks-General-MC_SetSequenceFB) | Selects the sequence (primary or secondary) to which the following commands are sent. |
| ChangeSpeedOverride | [MC_ChangeSpeedOverrideFB](FunctionBlocks-BasicMove-MC_ChangeSpeedOverrideFB) | Changes the speed override of the robot while it is moving. |
| ReadMessages | [MC_ReadMessagesFB](FunctionBlocks-Read-MC_ReadMessagesFB) | Fetches the pending messages of the robot controller into the message buffer of the library; used by the RobotTask. |
| CreateServerLog | [MC_CreateServerLogFB](FunctionBlocks-General-MC_CreateServerLogFB) | Makes the robot controller store a snapshot of its event log, system states and command register as a server log and returns its ID. |
| ReadServerLog | [MC_ReadServerLogFB](FunctionBlocks-General-MC_ReadServerLogFB) | Reads a server log of the robot controller line by line into an array of text lines. |
| CreateClientLog | *not in the library yet* |  |
| ReadClientLog | *not in the library yet* |  |
| ReadRobotReferenceDynamics | [MC_ReadRobotReferenceDynamicsFB](FunctionBlocks-Read-MC_ReadRobotReferenceDynamicsFB) | Reads the reference dynamics, the 100 % values to which the percentages of the motion commands refer. |
| WriteFrameData | [MC_WriteFrameDataFB](FunctionBlocks-Write-MC_WriteFrameDataFB) | Writes a user frame to the robot controller. |
| WriteToolData | [MC_WriteToolDataFB](FunctionBlocks-Write-MC_WriteToolDataFB) | Writes a tool to the robot controller. |
| WriteLoadData | [MC_WriteLoadDataFB](FunctionBlocks-Write-MC_WriteLoadDataFB) | Writes a load (payload) to the robot controller. |
| WriteRobotReferenceDynamics | [MC_WriteRobotReferenceDynamicsFB](FunctionBlocks-Write-MC_WriteRobotReferenceDynamicsFB) | Changes the reference dynamics, the 100 % values to which the percentages of the motion commands refer. |
| WriteRobotDefaultDynamics | [MC_WriteRobotDefaultDynamicsFB](FunctionBlocks-Write-MC_WriteRobotDefaultDynamicsFB) | Changes the default speed, acceleration and jerk that motions use when no value is given. |
| ReadRobotDefaultDynamics | [MC_ReadRobotDefaultDynamicsFB](FunctionBlocks-Read-MC_ReadRobotDefaultDynamicsFB) | Reads the default speed, acceleration and jerk that motions use when no value is given. |
| ReadFrameData | [MC_ReadFrameDataFB](FunctionBlocks-Read-MC_ReadFrameDataFB) | Reads a user frame stored on the robot controller. |
| ReadToolData | [MC_ReadToolDataFB](FunctionBlocks-Read-MC_ReadToolDataFB) | Reads a tool stored on the robot controller. |
| ReadLoadData | [MC_ReadLoadDataFB](FunctionBlocks-Read-MC_ReadLoadDataFB) | Reads a load (payload) stored on the robot controller. |
| ReadRobotSWLimits | [MC_ReadRobotSWLimitsFB](FunctionBlocks-Read-MC_ReadRobotSWLimitsFB) | Reads the software limits of the joints. |
| GroupJog | [MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB) | Jogs the robot in joints or in a Cartesian coordinate system, continuously or by increments. |
| MoveLinearAbsolute | [MC_MoveLinearAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveLinearAbsoluteFB) | Moves the tool on a straight line to an absolute Cartesian position. |
| MoveDirectAbsolute | [MC_MoveDirectAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveDirectAbsoluteFB) | Moves joint-interpolated to an absolute Cartesian position (point-to-point). |
| MoveAxesAbsolute | [MC_MoveAxesAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB) | Moves the joints to an absolute joint position (point-to-point). |
| GroupStop | [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB) | Stops the robot and clears all buffered motions. |
| GroupInterrupt | [MC_GroupInterruptFB](FunctionBlocks-BasicMove-MC_GroupInterruptFB) | Stops the robot on its path so that the interrupted motions can be resumed later. |
| GroupContinue | [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB) | Resumes motions that were interrupted with MC_GroupInterruptFB. |
| ReturnToPrimary | [MC_ReturnToPrimaryFB](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB) | Brings the robot back to the path it left during an interruption, so that the motions can continue. |

<a id="extended"></a>

## Extended

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Function&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Block&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Description&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| MoveLinearRelative | [MC_MoveLinearRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveLinearRelativeFB) | Moves the tool on a straight line by a distance relative to the current position. |
| MoveDirectRelative | [MC_MoveDirectRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveDirectRelativeFB) | Moves joint-interpolated to a Cartesian position given relative to the current position. |
| MoveAxesRelative | [MC_MoveAxesRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveAxesRelativeFB) | Moves the joints by given angles relative to their current position. |
| MoveLinearAbsoluteJ | [MC_MoveLinearAbsoluteJFB](FunctionBlocks-AdvancedMove-MC_MoveLinearAbsoluteJFB) | Moves the tool on a straight line to a target that is given as joint position. |
| MoveCircularAbsolute | [MC_MoveCircularAbsoluteFB](FunctionBlocks-AdvancedMove-MC_MoveCircularAbsoluteFB) | Moves the tool on a circular arc through an auxiliary point to a Cartesian target. |
| MoveCircularRelative | [MC_MoveCircularRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveCircularRelativeFB) | Moves the tool on a circular arc whose auxiliary point and end point are given relative to the current position. |
| MoveLinearOffset | [MC_MoveLinearOffsetFB](FunctionBlocks-AdvancedMove-MC_MoveLinearOffsetFB) | Moves on a straight line to a reference position plus an offset. |
| MoveDirectOffset | [MC_MoveDirectOffsetFB](FunctionBlocks-AdvancedMove-MC_MoveDirectOffsetFB) | Moves joint-interpolated to a reference position plus an offset. |
| WaitTime | [MC_WaitTimeFB](FunctionBlocks-Trigger-MC_WaitTimeFB) | Inserts a waiting time between two commands of a sequence. |
| ReadDigitalInputs | [MC_ReadDigitalInputsFB](FunctionBlocks-Read-MC_ReadDigitalInputsFB) | Reads up to 40 digital inputs (5 bytes) of the robot controller, once or continuously. |
| ReadDigitalOutputs | [MC_ReadDigitalOutputsFB](FunctionBlocks-Read-MC_ReadDigitalOutputsFB) | Reads up to 40 digital outputs (5 bytes) of the robot controller, once or continuously. |
| WriteDigitalOutputs | [MC_WriteDigitalOutputsFB](FunctionBlocks-Write-MC_WriteDigitalOutputsFB) | Writes a group of digital outputs of the robot controller. |
| ReadIntegers | [MC_ReadIntegersFB](FunctionBlocks-Read-MC_ReadIntegersFB) | Reads integer registers of the robot controller. |
| ReadReals | [MC_ReadRealsFB](FunctionBlocks-Read-MC_ReadRealsFB) | Reads real-number registers of the robot controller. |
| WriteIntegers | [MC_WriteIntegersFB](FunctionBlocks-Write-MC_WriteIntegersFB) | Writes integer registers of the robot controller. |
| WriteReals | [MC_WriteRealsFB](FunctionBlocks-Write-MC_WriteRealsFB) | Writes real-number registers of the robot controller. |
| MoveLinearCam | [MC_MoveLinearCamFB](FunctionBlocks-AdvancedMove-MC_MoveLinearCamFB) | Moves on a straight line and switches a digital output byte at a defined point of the path. |
| MoveDirectCam | [MC_MoveDirectCamFB](FunctionBlocks-AdvancedMove-MC_MoveDirectCamFB) | Moves point to point to a Cartesian position and switches a digital output byte at a defined point of the path. |
| MoveCircularCam | [MC_MoveCircularCamFB](FunctionBlocks-AdvancedMove-MC_MoveCircularCamFB) | Moves on a circular arc and switches a digital output byte at a defined point of the arc. |
| SetTriggerRegister | [MC_SetTriggerRegisterFB](FunctionBlocks-Trigger-MC_SetTriggerRegisterFB) | Fires a trigger when an input, output or register of the robot controller meets a condition. |
| SetTriggerLimit | [MC_SetTriggerLimitFB](FunctionBlocks-Trigger-MC_SetTriggerLimitFB) | Fires a trigger when a physical value exceeds a limit: joint current, force, following error or temperature. |
| SetTriggerUser | [MC_SetTriggerUserFB](FunctionBlocks-Trigger-MC_SetTriggerUserFB) | Fires a trigger on request of the PLC program. |
| SetTriggerError | [MC_SetTriggerErrorFB](FunctionBlocks-Trigger-MC_SetTriggerErrorFB) | Fires a trigger when the robot reports an error or a message. |
| ReactAtTrigger | [MC_ReactAtTriggerFB](FunctionBlocks-Trigger-MC_ReactAtTriggerFB) | Lets the robot react by itself when a trigger fires: interrupt, stop, disable or abort. |
| WaitForTrigger | [MC_WaitForTriggerFB](FunctionBlocks-Trigger-MC_WaitForTriggerFB) | Holds the sequence of the robot until a trigger fires. |
| ReadSystemVariable | [MC_ReadSystemVariableFB](FunctionBlocks-Read-MC_ReadSystemVariableFB) | Reads up to 8 system parameters of the robot controller, e.g. serial number or firmware version. |
| WriteSystemVariable | [MC_WriteSystemVariableFB](FunctionBlocks-Write-MC_WriteSystemVariableFB) | Writes up to 8 system parameters of the robot controller. |
| CalculateForwardKinematic | [MC_CalculateForwardKinematicFB](FunctionBlocks-Calculation-MC_CalculateForwardKinematicFB) | Calculates the Cartesian position that belongs to a joint position. |
| CalculateInverseKinematic | [MC_CalculateInverseKinematicFB](FunctionBlocks-Calculation-MC_CalculateInverseKinematicFB) | Calculates the joint position that belongs to a Cartesian position. |
| CalculateCartesianPosition | [MC_CalculateCartesianPositionFB](FunctionBlocks-Calculation-MC_CalculateCartesianPositionFB) | Converts a Cartesian position from one frame into another without moving the robot. |
| CalculateTool | [MC_CalculateToolFB](FunctionBlocks-Calculation-MC_CalculateToolFB) | Calculates the tool data (TCP) from poses taught at a fixed point. |
| CalculateFrame | [MC_CalculateFrameFB](FunctionBlocks-Calculation-MC_CalculateFrameFB) | Calculates a user frame from taught points. |
| ActivateNextCommand | [MC_ActivateNextCommandFB](FunctionBlocks-Additional-MC_ActivateNextCommandFB) | Ends the active motion at once and lets the robot continue with the next command in the buffer. |
| ShiftPosition | [MC_ShiftPositionFB](FunctionBlocks-Additional-MC_ShiftPositionFB) | Lets the robot controller mirror, rotate or shift a position without moving the robot. |
| CallSubprogram | [MC_CallSubprogramFB](FunctionBlocks-Additional-MC_CallSubprogramFB) | Starts a program of the robot vendor on the robot controller and exchanges data with it. |
| WriteCallSubprogramCyclic | [MC_WriteCallSubprogramCyclicFB](FunctionBlocks-Additional-MC_WriteCallSubprogramCyclicFB) | Sends cyclic data from the PLC to a running subprogram. |
| ReadCallSubprogramCyclic | [MC_ReadCallSubprogramCyclicFB](FunctionBlocks-Additional-MC_ReadCallSubprogramCyclicFB) | Reads the cyclic data that a running subprogram sends to the PLC. |

<a id="optional"></a>

## Optional

| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Function&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Block&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Description&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| ReadDHParameter | [MC_ReadDHParameterFB](FunctionBlocks-Read-MC_ReadDHParameterFB) | Reads the Denavit-Hartenberg parameters that describe the kinematics of the robot. |
| RestartController | [MC_RestartControllerFB](FunctionBlocks-General-MC_RestartControllerFB) | Restarts the robot controller; the RobotTask connects again when it is back. |
| ReadActualTCPVelocity | [MC_ReadActualTCPVelocityFB](FunctionBlocks-Read-MC_ReadActualTCPVelocityFB) | Reads the current speed of the tool center point. |
| UserLogin | [MC_UserLoginFB](FunctionBlocks-General-MC_UserLoginFB) | Logs a user in on the robot controller. |
| SwitchLanguage | [MC_SwitchLanguageFB](FunctionBlocks-General-MC_SwitchLanguageFB) | Changes the language of the teach pendant. |
| WriteRobotSWLimits | [MC_WriteRobotSWLimitsFB](FunctionBlocks-Write-MC_WriteRobotSWLimitsFB) | Changes the software limits of the joints. |
| SetOperationMode | [MC_SetOperationModeFB](FunctionBlocks-General-MC_SetOperationModeFB) | Switches the robot controller between the external operation modes (automatic, T1 and T2 external). |
| ReadWorkArea | [MC_ReadWorkAreaFB](FunctionBlocks-WorkAreas-MC_ReadWorkAreaFB) | Reads the definition of a work area. |
| WriteWorkArea | [MC_WriteWorkAreaFB](FunctionBlocks-WorkAreas-MC_WriteWorkAreaFB) | Defines a work area (box, cylinder, sphere or joint ranges) and the reaction of the robot to it. |
| ActivateWorkArea | [MC_ActivateWorkAreaFB](FunctionBlocks-WorkAreas-MC_ActivateWorkAreaFB) | Activates or deactivates a work area and chooses how the robot reacts to it. |
| MonitorWorkArea | [MC_MonitorWorkAreaFB](FunctionBlocks-WorkAreas-MC_MonitorWorkAreaFB) | Reports whether the robot is inside or outside the active work areas. |
| MoveApproachLinear | [MC_MoveApproachLinearFB](FunctionBlocks-AdvancedMove-MC_MoveApproachLinearFB) | Moves on straight lines to an auxiliary point next to the target (target plus offset) and then to the target, e.g. to approach a part. |
| MoveDepartLinear | [MC_MoveDepartLinearFB](FunctionBlocks-AdvancedMove-MC_MoveDepartLinearFB) | Moves on straight lines away from the current position by an offset and then to the target, e.g. to leave a part. |
| MoveApproachDirect | [MC_MoveApproachDirectFB](FunctionBlocks-AdvancedMove-MC_MoveApproachDirectFB) | Moves point-to-point to an auxiliary point next to the target (target plus offset) and then straight to the target, e.g. to approach a part. |
| MoveDepartDirect | [MC_MoveDepartDirectFB](FunctionBlocks-AdvancedMove-MC_MoveDepartDirectFB) | Moves away from the current position by an offset and then point-to-point to the target, e.g. to leave a part. |
| SearchHardStop | [MC_SearchHardStopFB](FunctionBlocks-SearchHardstop-MC_SearchHardStopFB) | Moves on a straight line until the robot touches an obstacle, e.g. to find the height of a surface. |
| SearchHardStopJ | [MC_SearchHardStopJFB](FunctionBlocks-SearchHardstop-MC_SearchHardStopJFB) | Moves point-to-point to a joint position until the robot touches an obstacle. |
| MovePickPlaceLinear | [MC_MovePickPlaceLinearFB](FunctionBlocks-AdvancedMove-MC_MovePickPlaceLinearFB) | Moves away from the current position, to an auxiliary point next to the target and to the target on straight lines, in one command – as needed to pick or place a part. |
| MovePickPlaceDirect | [MC_MovePickPlaceDirectFB](FunctionBlocks-AdvancedMove-MC_MovePickPlaceDirectFB) | Moves away from the current position, point-to-point to an auxiliary point next to the target and straight to the target, in one command – as needed to pick or place a part. |
| ActivateConveyorTracking | [MC_ActivateConveyorTrackingFB](FunctionBlocks-ConveyorTracking-MC_ActivateConveyorTrackingFB) | Switches conveyor tracking on while the block is enabled; the encoder is read by the robot controller or the PLC. |
| RedefineTrackingPos | [MC_RedefineTrackingPosFB](FunctionBlocks-ConveyorTracking-MC_RedefineTrackingPosFB) | Tells the robot where a detected part lies on the conveyor and assigns it to a tracking frame. |
| SyncToConveyor | [MC_SyncToConveyorFB](FunctionBlocks-ConveyorTracking-MC_SyncToConveyorFB) | Synchronizes the robot with the part in a tracking frame, so that the following motions move with it. |
| ConfigureConveyor | [MC_ConfigureConveyorFB](FunctionBlocks-ConveyorTracking-MC_ConfigureConveyorFB) | Writes the configuration of a conveyor: origin, type and the zones in which the robot follows it. |
| MoveSuperImposed | [MC_MoveSuperImposedFB](FunctionBlocks-SuperImposing-MC_MoveSuperImposedFB) | Adds an offset to a running motion without interrupting it, e.g. a correction measured by a sensor. |
| MoveSuperImposedDynamic | [MC_MoveSuperImposedDynamicFB](FunctionBlocks-SuperImposing-MC_MoveSuperImposedDynamicFB) | Superimposes an offset on the running motion that follows every change while the block is enabled, e.g. for seam tracking. |
| ReadAnalogInput | [MC_ReadAnalogInputFB](FunctionBlocks-Read-MC_ReadAnalogInputFB) | Reads an analog input of the robot controller. |
| ReadAnalogOutput | [MC_ReadAnalogOutputFB](FunctionBlocks-Read-MC_ReadAnalogOutputFB) | Reads the current value of an analog output of the robot controller. |
| WriteAnalogOutput | [MC_WriteAnalogOutputFB](FunctionBlocks-Write-MC_WriteAnalogOutputFB) | Writes an analog output of the robot controller. |
| MeasuringInput | [MC_MeasuringInputFB](FunctionBlocks-Additional-MC_MeasuringInputFB) | Latches the robot position at an edge of a digital input (touch probe). |
| AbortMeasuringInput | [MC_AbortMeasuringInputFB](FunctionBlocks-Additional-MC_AbortMeasuringInputFB) | Stops a measuring input that was started with MC_MeasuringInputFB before it has captured a position. |
| SetTriggerMotion | [MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB) | Fires a trigger at a point of a motion, defined by distance, speed or time. |
| OpenBrake | [MC_OpenBrakeFB](FunctionBlocks-Additional-MC_OpenBrakeFB) | Releases the brakes of selected axes while the block is enabled, e.g. to free a trapped part after a collision. |
| PathAccuracyMode | [MC_PathAccuracyModeFB](FunctionBlocks-Additional-MC_PathAccuracyModeFB) | Runs the robot in a high path accuracy mode while the block is enabled. |
| AvoidSingularity | [MC_AvoidSingularityFB](FunctionBlocks-Additional-MC_AvoidSingularityFB) | Chooses how the robot passes singular poses while the block is enabled. |
| ForceControl | [MC_ForceControlFB](FunctionBlocks-ForceControl-MC_ForceControlFB) | Controls a force or torque at the tool while the robot moves or stands, e.g. for pressing or grinding. |
| ForceLimit | [MC_ForceLimitFB](FunctionBlocks-ForceControl-MC_ForceLimitFB) | Limits the force or torque the robot applies during its motions while the block is enabled. |
| ReadActualForce | [MC_ReadActualForceFB](FunctionBlocks-ForceControl-MC_ReadActualForceFB) | Reads the current force and torque at the tool. |
| BrakeTest | [MC_BrakeTestFB](FunctionBlocks-Additional-MC_BrakeTestFB) | Runs the brake test of the robot and reports the result of every tested axis. |
| SoftSwitchTCP | [MC_SoftSwitchTcpFB](FunctionBlocks-Additional-MC_SoftSwitchTcpFB) | Makes the standing robot compliant, so that it can be pushed by hand or by a part and stays where it is pushed. |
| CreateSpline | [MC_CreateSplineFB](FunctionBlocks-Spline-MC_CreateSplineFB) | Creates a spline on the robot controller from points stored in the PLC. |
| DeleteSpline | [MC_DeleteSplineFB](FunctionBlocks-Spline-MC_DeleteSplineFB) | Deletes a spline from the robot controller. |
| MoveSpline | [MC_MoveSplineFB](FunctionBlocks-Spline-MC_MoveSplineFB) | Moves the robot along a spline created before. |
| DynamicSpline | [MC_DynamicSplineFB](FunctionBlocks-Spline-MC_DynamicSplineFB) | Creates a spline and moves along it at the same time, so that points can be sent while the robot is moving. |
| LoadMeasurementAutomatic | [MC_LoadMeasurementAutomaticFB](FunctionBlocks-Calculation-MC_LoadMeasurementAutomaticFB) | Lets the robot measure mass, centre of gravity and inertia of its load with a short measurement motion. |
| LoadMeasurementSequential | [MC_LoadMeasurementSequentialFB](FunctionBlocks-Calculation-MC_LoadMeasurementSequentialFB) | Measures the load step by step in four poses chosen by the user. |
| CollisionDetection | [MC_CollisionDetectionFB](FunctionBlocks-Additional-MC_CollisionDetectionFB) | Switches the collision detection of the robot on or off and sets its sensitivity. |
| FreeDrive | [MC_FreeDriveFB](FunctionBlocks-Additional-MC_FreeDriveFB) | Lets an operator guide the robot by hand while the block is enabled (T1 external, enabling switch pressed). |
| UnitMeasurement | [MC_UnitMeasurementFB](FunctionBlocks-Additional-MC_UnitMeasurementFB) | Measures a distance, a path length or a time on the robot controller between a start and a stop event. |
| ReadSafeReferencePosition | [MC_ReadSafeReferencePositionFB](FunctionBlocks-Additional-MC_ReadSafeReferencePositionFB) | Reads one of the safe reference positions defined during the safety commissioning of the robot. |
| SafeReferencing | [MC_SafeReferencingFB](FunctionBlocks-Additional-MC_SafeReferencingFB) | Moves the robot to a safe reference position so that the robot controller can validate the position. |

