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

   In C++ look at the bits you need:

   ```cpp
   client.wait_initialized(15.0);
   const auto& f = client.program().axes_group.State.RobotData.RCSupportedFunctions;
   std::printf("MoveCircularAbsolute: %s\n", f.MoveCircularAbsolute ? "yes" : "no");
   std::printf("WriteDigitalOutputs:  %s\n", f.WriteDigitalOutputs ? "yes" : "no");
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

```cpp
if (client.program().user_data.RCSupportedFunctions.MoveCircularAbsolute) {
    // MC_MoveCircularAbsoluteFB
} else {
    // two MC_MoveLinearAbsoluteFB
}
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

<table>
<tr><th width="220">Function</th><th width="260">Block</th><th width="309">Description</th></tr>
<tr><td>RobotTask</td><td><a href="FunctionBlocks-General-MC_RobotTaskFB">MC_RobotTaskFB</a></td><td>Runs the interface: exchanges the telegrams with the robot controller, initializes and synchronizes the connection; called once per cycle.</td></tr>
<tr><td>ReadRobotData</td><td><a href="FunctionBlocks-Read-MC_ReadRobotDataFB">MC_ReadRobotDataFB</a></td><td>Reads the fixed data of the robot: vendor, controller, axes, cycle time and the supported functions; used by the RobotTask.</td></tr>
<tr><td>EnableRobot</td><td><a href="FunctionBlocks-General-MC_EnableRobotFB">MC_EnableRobotFB</a></td><td>Switches the drives of the robot on and keeps them on while the block is enabled.</td></tr>
<tr><td>GroupReset</td><td><a href="FunctionBlocks-General-MC_GroupResetFB">MC_GroupResetFB</a></td><td>Acknowledges the pending errors of the robot controller and of the library.</td></tr>
<tr><td>ReadActualPosition</td><td><a href="FunctionBlocks-Read-MC_ReadActualPositionFB">MC_ReadActualPositionFB</a></td><td>Reads the current position once: Cartesian with configuration and turns, and the joint values.</td></tr>
<tr><td>ReadActualPositionCyclic</td><td><a href="FunctionBlocks-Read-MC_ReadActualPositionCyclicFB">MC_ReadActualPositionCyclicFB</a></td><td>Provides the current position of the robot in every cycle from the cyclic data of the telegram.</td></tr>
<tr><td>ExchangeConfiguration</td><td><a href="FunctionBlocks-Additional-MC_ExchangeConfigurationFB">MC_ExchangeConfigurationFB</a></td><td>Exchanges the basic configuration between PLC and robot controller during the start of the interface; used by the RobotTask.</td></tr>
<tr><td>SetSequence</td><td><a href="FunctionBlocks-General-MC_SetSequenceFB">MC_SetSequenceFB</a></td><td>Selects the sequence (primary or secondary) to which the following commands are sent.</td></tr>
<tr><td>ChangeSpeedOverride</td><td><a href="FunctionBlocks-BasicMove-MC_ChangeSpeedOverrideFB">MC_ChangeSpeedOverrideFB</a></td><td>Changes the speed override of the robot while it is moving.</td></tr>
<tr><td>ReadMessages</td><td><a href="FunctionBlocks-Read-MC_ReadMessagesFB">MC_ReadMessagesFB</a></td><td>Fetches the pending messages of the robot controller into the message buffer of the library; used by the RobotTask.</td></tr>
<tr><td>CreateServerLog</td><td><a href="FunctionBlocks-General-MC_CreateServerLogFB">MC_CreateServerLogFB</a></td><td>Makes the robot controller store a snapshot of its event log, system states and command register as a server log and returns its ID.</td></tr>
<tr><td>ReadServerLog</td><td><a href="FunctionBlocks-General-MC_ReadServerLogFB">MC_ReadServerLogFB</a></td><td>Reads a server log of the robot controller line by line into an array of text lines.</td></tr>
<tr><td>CreateClientLog</td><td><i>not in the library yet</i></td><td></td></tr>
<tr><td>ReadClientLog</td><td><i>not in the library yet</i></td><td></td></tr>
<tr><td>ReadRobotReferenceDynamics</td><td><a href="FunctionBlocks-Read-MC_ReadRobotReferenceDynamicsFB">MC_ReadRobotReferenceDynamicsFB</a></td><td>Reads the reference dynamics, the 100 % values to which the percentages of the motion commands refer.</td></tr>
<tr><td>WriteFrameData</td><td><a href="FunctionBlocks-Write-MC_WriteFrameDataFB">MC_WriteFrameDataFB</a></td><td>Writes a user frame to the robot controller.</td></tr>
<tr><td>WriteToolData</td><td><a href="FunctionBlocks-Write-MC_WriteToolDataFB">MC_WriteToolDataFB</a></td><td>Writes a tool to the robot controller.</td></tr>
<tr><td>WriteLoadData</td><td><a href="FunctionBlocks-Write-MC_WriteLoadDataFB">MC_WriteLoadDataFB</a></td><td>Writes a load (payload) to the robot controller.</td></tr>
<tr><td>WriteRobotReferenceDynamics</td><td><a href="FunctionBlocks-Write-MC_WriteRobotReferenceDynamicsFB">MC_WriteRobotReferenceDynamicsFB</a></td><td>Changes the reference dynamics, the 100 % values to which the percentages of the motion commands refer.</td></tr>
<tr><td>WriteRobotDefaultDynamics</td><td><a href="FunctionBlocks-Write-MC_WriteRobotDefaultDynamicsFB">MC_WriteRobotDefaultDynamicsFB</a></td><td>Changes the default speed, acceleration and jerk that motions use when no value is given.</td></tr>
<tr><td>ReadRobotDefaultDynamics</td><td><a href="FunctionBlocks-Read-MC_ReadRobotDefaultDynamicsFB">MC_ReadRobotDefaultDynamicsFB</a></td><td>Reads the default speed, acceleration and jerk that motions use when no value is given.</td></tr>
<tr><td>ReadFrameData</td><td><a href="FunctionBlocks-Read-MC_ReadFrameDataFB">MC_ReadFrameDataFB</a></td><td>Reads a user frame stored on the robot controller.</td></tr>
<tr><td>ReadToolData</td><td><a href="FunctionBlocks-Read-MC_ReadToolDataFB">MC_ReadToolDataFB</a></td><td>Reads a tool stored on the robot controller.</td></tr>
<tr><td>ReadLoadData</td><td><a href="FunctionBlocks-Read-MC_ReadLoadDataFB">MC_ReadLoadDataFB</a></td><td>Reads a load (payload) stored on the robot controller.</td></tr>
<tr><td>ReadRobotSWLimits</td><td><a href="FunctionBlocks-Read-MC_ReadRobotSWLimitsFB">MC_ReadRobotSWLimitsFB</a></td><td>Reads the software limits of the joints.</td></tr>
<tr><td>GroupJog</td><td><a href="FunctionBlocks-BasicMove-MC_GroupJogFB">MC_GroupJogFB</a></td><td>Jogs the robot in joints or in a Cartesian coordinate system, continuously or by increments.</td></tr>
<tr><td>MoveLinearAbsolute</td><td><a href="FunctionBlocks-BasicMove-MC_MoveLinearAbsoluteFB">MC_MoveLinearAbsoluteFB</a></td><td>Moves the tool on a straight line to an absolute Cartesian position.</td></tr>
<tr><td>MoveDirectAbsolute</td><td><a href="FunctionBlocks-BasicMove-MC_MoveDirectAbsoluteFB">MC_MoveDirectAbsoluteFB</a></td><td>Moves joint-interpolated to an absolute Cartesian position (point-to-point).</td></tr>
<tr><td>MoveAxesAbsolute</td><td><a href="FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB">MC_MoveAxesAbsoluteFB</a></td><td>Moves the joints to an absolute joint position (point-to-point).</td></tr>
<tr><td>GroupStop</td><td><a href="FunctionBlocks-BasicMove-MC_GroupStopFB">MC_GroupStopFB</a></td><td>Stops the robot and clears all buffered motions.</td></tr>
<tr><td>GroupInterrupt</td><td><a href="FunctionBlocks-BasicMove-MC_GroupInterruptFB">MC_GroupInterruptFB</a></td><td>Stops the robot on its path so that the interrupted motions can be resumed later.</td></tr>
<tr><td>GroupContinue</td><td><a href="FunctionBlocks-BasicMove-MC_GroupContinueFB">MC_GroupContinueFB</a></td><td>Resumes motions that were interrupted with MC_GroupInterruptFB.</td></tr>
<tr><td>ReturnToPrimary</td><td><a href="FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB">MC_ReturnToPrimaryFB</a></td><td>Brings the robot back to the path it left during an interruption, so that the motions can continue.</td></tr>
</table>

<a id="extended"></a>

## Extended

<table>
<tr><th width="220">Function</th><th width="260">Block</th><th width="309">Description</th></tr>
<tr><td>MoveLinearRelative</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveLinearRelativeFB">MC_MoveLinearRelativeFB</a></td><td>Moves the tool on a straight line by a distance relative to the current position.</td></tr>
<tr><td>MoveDirectRelative</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveDirectRelativeFB">MC_MoveDirectRelativeFB</a></td><td>Moves joint-interpolated to a Cartesian position given relative to the current position.</td></tr>
<tr><td>MoveAxesRelative</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveAxesRelativeFB">MC_MoveAxesRelativeFB</a></td><td>Moves the joints by given angles relative to their current position.</td></tr>
<tr><td>MoveLinearAbsoluteJ</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveLinearAbsoluteJFB">MC_MoveLinearAbsoluteJFB</a></td><td>Moves the tool on a straight line to a target that is given as joint position.</td></tr>
<tr><td>MoveCircularAbsolute</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveCircularAbsoluteFB">MC_MoveCircularAbsoluteFB</a></td><td>Moves the tool on a circular arc through an auxiliary point to a Cartesian target.</td></tr>
<tr><td>MoveCircularRelative</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveCircularRelativeFB">MC_MoveCircularRelativeFB</a></td><td>Moves the tool on a circular arc whose auxiliary point and end point are given relative to the current position.</td></tr>
<tr><td>MoveLinearOffset</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveLinearOffsetFB">MC_MoveLinearOffsetFB</a></td><td>Moves on a straight line to a reference position plus an offset.</td></tr>
<tr><td>MoveDirectOffset</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveDirectOffsetFB">MC_MoveDirectOffsetFB</a></td><td>Moves joint-interpolated to a reference position plus an offset.</td></tr>
<tr><td>WaitTime</td><td><a href="FunctionBlocks-Trigger-MC_WaitTimeFB">MC_WaitTimeFB</a></td><td>Inserts a waiting time between two commands of a sequence.</td></tr>
<tr><td>ReadDigitalInputs</td><td><a href="FunctionBlocks-Read-MC_ReadDigitalInputsFB">MC_ReadDigitalInputsFB</a></td><td>Reads up to 40 digital inputs (5 bytes) of the robot controller, once or continuously.</td></tr>
<tr><td>ReadDigitalOutputs</td><td><a href="FunctionBlocks-Read-MC_ReadDigitalOutputsFB">MC_ReadDigitalOutputsFB</a></td><td>Reads up to 40 digital outputs (5 bytes) of the robot controller, once or continuously.</td></tr>
<tr><td>WriteDigitalOutputs</td><td><a href="FunctionBlocks-Write-MC_WriteDigitalOutputsFB">MC_WriteDigitalOutputsFB</a></td><td>Writes a group of digital outputs of the robot controller.</td></tr>
<tr><td>ReadIntegers</td><td><a href="FunctionBlocks-Read-MC_ReadIntegersFB">MC_ReadIntegersFB</a></td><td>Reads integer registers of the robot controller.</td></tr>
<tr><td>ReadReals</td><td><a href="FunctionBlocks-Read-MC_ReadRealsFB">MC_ReadRealsFB</a></td><td>Reads real-number registers of the robot controller.</td></tr>
<tr><td>WriteIntegers</td><td><a href="FunctionBlocks-Write-MC_WriteIntegersFB">MC_WriteIntegersFB</a></td><td>Writes integer registers of the robot controller.</td></tr>
<tr><td>WriteReals</td><td><a href="FunctionBlocks-Write-MC_WriteRealsFB">MC_WriteRealsFB</a></td><td>Writes real-number registers of the robot controller.</td></tr>
<tr><td>MoveLinearCam</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveLinearCamFB">MC_MoveLinearCamFB</a></td><td>Moves on a straight line and switches a digital output byte at a defined point of the path.</td></tr>
<tr><td>MoveDirectCam</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveDirectCamFB">MC_MoveDirectCamFB</a></td><td>Moves point to point to a Cartesian position and switches a digital output byte at a defined point of the path.</td></tr>
<tr><td>MoveCircularCam</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveCircularCamFB">MC_MoveCircularCamFB</a></td><td>Moves on a circular arc and switches a digital output byte at a defined point of the arc.</td></tr>
<tr><td>SetTriggerRegister</td><td><a href="FunctionBlocks-Trigger-MC_SetTriggerRegisterFB">MC_SetTriggerRegisterFB</a></td><td>Fires a trigger when an input, output or register of the robot controller meets a condition.</td></tr>
<tr><td>SetTriggerLimit</td><td><a href="FunctionBlocks-Trigger-MC_SetTriggerLimitFB">MC_SetTriggerLimitFB</a></td><td>Fires a trigger when a physical value exceeds a limit: joint current, force, following error or temperature.</td></tr>
<tr><td>SetTriggerUser</td><td><a href="FunctionBlocks-Trigger-MC_SetTriggerUserFB">MC_SetTriggerUserFB</a></td><td>Fires a trigger on request of the PLC program.</td></tr>
<tr><td>SetTriggerError</td><td><a href="FunctionBlocks-Trigger-MC_SetTriggerErrorFB">MC_SetTriggerErrorFB</a></td><td>Fires a trigger when the robot reports an error or a message.</td></tr>
<tr><td>ReactAtTrigger</td><td><a href="FunctionBlocks-Trigger-MC_ReactAtTriggerFB">MC_ReactAtTriggerFB</a></td><td>Lets the robot react by itself when a trigger fires: interrupt, stop, disable or abort.</td></tr>
<tr><td>WaitForTrigger</td><td><a href="FunctionBlocks-Trigger-MC_WaitForTriggerFB">MC_WaitForTriggerFB</a></td><td>Holds the sequence of the robot until a trigger fires.</td></tr>
<tr><td>ReadSystemVariable</td><td><a href="FunctionBlocks-Read-MC_ReadSystemVariableFB">MC_ReadSystemVariableFB</a></td><td>Reads up to 8 system parameters of the robot controller, e.g. serial number or firmware version.</td></tr>
<tr><td>WriteSystemVariable</td><td><a href="FunctionBlocks-Write-MC_WriteSystemVariableFB">MC_WriteSystemVariableFB</a></td><td>Writes up to 8 system parameters of the robot controller.</td></tr>
<tr><td>CalculateForwardKinematic</td><td><a href="FunctionBlocks-Calculation-MC_CalculateForwardKinematicFB">MC_CalculateForwardKinematicFB</a></td><td>Calculates the Cartesian position that belongs to a joint position.</td></tr>
<tr><td>CalculateInverseKinematic</td><td><a href="FunctionBlocks-Calculation-MC_CalculateInverseKinematicFB">MC_CalculateInverseKinematicFB</a></td><td>Calculates the joint position that belongs to a Cartesian position.</td></tr>
<tr><td>CalculateCartesianPosition</td><td><a href="FunctionBlocks-Calculation-MC_CalculateCartesianPositionFB">MC_CalculateCartesianPositionFB</a></td><td>Converts a Cartesian position from one frame into another without moving the robot.</td></tr>
<tr><td>CalculateTool</td><td><a href="FunctionBlocks-Calculation-MC_CalculateToolFB">MC_CalculateToolFB</a></td><td>Calculates the tool data (TCP) from poses taught at a fixed point.</td></tr>
<tr><td>CalculateFrame</td><td><a href="FunctionBlocks-Calculation-MC_CalculateFrameFB">MC_CalculateFrameFB</a></td><td>Calculates a user frame from taught points.</td></tr>
<tr><td>ActivateNextCommand</td><td><a href="FunctionBlocks-Additional-MC_ActivateNextCommandFB">MC_ActivateNextCommandFB</a></td><td>Ends the active motion at once and lets the robot continue with the next command in the buffer.</td></tr>
<tr><td>ShiftPosition</td><td><a href="FunctionBlocks-Additional-MC_ShiftPositionFB">MC_ShiftPositionFB</a></td><td>Lets the robot controller mirror, rotate or shift a position without moving the robot.</td></tr>
<tr><td>CallSubprogram</td><td><a href="FunctionBlocks-Additional-MC_CallSubprogramFB">MC_CallSubprogramFB</a></td><td>Starts a program of the robot vendor on the robot controller and exchanges data with it.</td></tr>
<tr><td>WriteCallSubprogramCyclic</td><td><a href="FunctionBlocks-Additional-MC_WriteCallSubprogramCyclicFB">MC_WriteCallSubprogramCyclicFB</a></td><td>Sends cyclic data from the PLC to a running subprogram.</td></tr>
<tr><td>ReadCallSubprogramCyclic</td><td><a href="FunctionBlocks-Additional-MC_ReadCallSubprogramCyclicFB">MC_ReadCallSubprogramCyclicFB</a></td><td>Reads the cyclic data that a running subprogram sends to the PLC.</td></tr>
</table>

<a id="optional"></a>

## Optional

<table>
<tr><th width="220">Function</th><th width="260">Block</th><th width="309">Description</th></tr>
<tr><td>ReadDHParameter</td><td><a href="FunctionBlocks-Read-MC_ReadDHParameterFB">MC_ReadDHParameterFB</a></td><td>Reads the Denavit-Hartenberg parameters that describe the kinematics of the robot.</td></tr>
<tr><td>RestartController</td><td><a href="FunctionBlocks-General-MC_RestartControllerFB">MC_RestartControllerFB</a></td><td>Restarts the robot controller; the RobotTask connects again when it is back.</td></tr>
<tr><td>ReadActualTCPVelocity</td><td><a href="FunctionBlocks-Read-MC_ReadActualTCPVelocityFB">MC_ReadActualTCPVelocityFB</a></td><td>Reads the current speed of the tool center point.</td></tr>
<tr><td>UserLogin</td><td><a href="FunctionBlocks-General-MC_UserLoginFB">MC_UserLoginFB</a></td><td>Logs a user in on the robot controller.</td></tr>
<tr><td>SwitchLanguage</td><td><a href="FunctionBlocks-General-MC_SwitchLanguageFB">MC_SwitchLanguageFB</a></td><td>Changes the language of the teach pendant.</td></tr>
<tr><td>WriteRobotSWLimits</td><td><a href="FunctionBlocks-Write-MC_WriteRobotSWLimitsFB">MC_WriteRobotSWLimitsFB</a></td><td>Changes the software limits of the joints.</td></tr>
<tr><td>SetOperationMode</td><td><a href="FunctionBlocks-General-MC_SetOperationModeFB">MC_SetOperationModeFB</a></td><td>Switches the robot controller between the external operation modes (automatic, T1 and T2 external).</td></tr>
<tr><td>ReadWorkArea</td><td><a href="FunctionBlocks-WorkAreas-MC_ReadWorkAreaFB">MC_ReadWorkAreaFB</a></td><td>Reads the definition of a work area.</td></tr>
<tr><td>WriteWorkArea</td><td><a href="FunctionBlocks-WorkAreas-MC_WriteWorkAreaFB">MC_WriteWorkAreaFB</a></td><td>Defines a work area (box, cylinder, sphere or joint ranges) and the reaction of the robot to it.</td></tr>
<tr><td>ActivateWorkArea</td><td><a href="FunctionBlocks-WorkAreas-MC_ActivateWorkAreaFB">MC_ActivateWorkAreaFB</a></td><td>Activates or deactivates a work area and chooses how the robot reacts to it.</td></tr>
<tr><td>MonitorWorkArea</td><td><a href="FunctionBlocks-WorkAreas-MC_MonitorWorkAreaFB">MC_MonitorWorkAreaFB</a></td><td>Reports whether the robot is inside or outside the active work areas.</td></tr>
<tr><td>MoveApproachLinear</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveApproachLinearFB">MC_MoveApproachLinearFB</a></td><td>Moves on straight lines to an auxiliary point next to the target (target plus offset) and then to the target, e.g. to approach a part.</td></tr>
<tr><td>MoveDepartLinear</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveDepartLinearFB">MC_MoveDepartLinearFB</a></td><td>Moves on straight lines away from the current position by an offset and then to the target, e.g. to leave a part.</td></tr>
<tr><td>MoveApproachDirect</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveApproachDirectFB">MC_MoveApproachDirectFB</a></td><td>Moves point-to-point to an auxiliary point next to the target (target plus offset) and then straight to the target, e.g. to approach a part.</td></tr>
<tr><td>MoveDepartDirect</td><td><a href="FunctionBlocks-AdvancedMove-MC_MoveDepartDirectFB">MC_MoveDepartDirectFB</a></td><td>Moves away from the current position by an offset and then point-to-point to the target, e.g. to leave a part.</td></tr>
<tr><td>SearchHardStop</td><td><a href="FunctionBlocks-SearchHardstop-MC_SearchHardStopFB">MC_SearchHardStopFB</a></td><td>Moves on a straight line until the robot touches an obstacle, e.g. to find the height of a surface.</td></tr>
<tr><td>SearchHardStopJ</td><td><a href="FunctionBlocks-SearchHardstop-MC_SearchHardStopJFB">MC_SearchHardStopJFB</a></td><td>Moves point-to-point to a joint position until the robot touches an obstacle.</td></tr>
<tr><td>MovePickPlaceLinear</td><td><a href="FunctionBlocks-AdvancedMove-MC_MovePickPlaceLinearFB">MC_MovePickPlaceLinearFB</a></td><td>Moves away from the current position, to an auxiliary point next to the target and to the target on straight lines, in one command – as needed to pick or place a part.</td></tr>
<tr><td>MovePickPlaceDirect</td><td><a href="FunctionBlocks-AdvancedMove-MC_MovePickPlaceDirectFB">MC_MovePickPlaceDirectFB</a></td><td>Moves away from the current position, point-to-point to an auxiliary point next to the target and straight to the target, in one command – as needed to pick or place a part.</td></tr>
<tr><td>ActivateConveyorTracking</td><td><a href="FunctionBlocks-ConveyorTracking-MC_ActivateConveyorTrackingFB">MC_ActivateConveyorTrackingFB</a></td><td>Switches conveyor tracking on while the block is enabled; the encoder is read by the robot controller or the PLC.</td></tr>
<tr><td>RedefineTrackingPos</td><td><a href="FunctionBlocks-ConveyorTracking-MC_RedefineTrackingPosFB">MC_RedefineTrackingPosFB</a></td><td>Tells the robot where a detected part lies on the conveyor and assigns it to a tracking frame.</td></tr>
<tr><td>SyncToConveyor</td><td><a href="FunctionBlocks-ConveyorTracking-MC_SyncToConveyorFB">MC_SyncToConveyorFB</a></td><td>Synchronizes the robot with the part in a tracking frame, so that the following motions move with it.</td></tr>
<tr><td>ConfigureConveyor</td><td><a href="FunctionBlocks-ConveyorTracking-MC_ConfigureConveyorFB">MC_ConfigureConveyorFB</a></td><td>Writes the configuration of a conveyor: origin, type and the zones in which the robot follows it.</td></tr>
<tr><td>MoveSuperImposed</td><td><a href="FunctionBlocks-SuperImposing-MC_MoveSuperImposedFB">MC_MoveSuperImposedFB</a></td><td>Adds an offset to a running motion without interrupting it, e.g. a correction measured by a sensor.</td></tr>
<tr><td>MoveSuperImposedDynamic</td><td><a href="FunctionBlocks-SuperImposing-MC_MoveSuperImposedDynamicFB">MC_MoveSuperImposedDynamicFB</a></td><td>Superimposes an offset on the running motion that follows every change while the block is enabled, e.g. for seam tracking.</td></tr>
<tr><td>ReadAnalogInput</td><td><a href="FunctionBlocks-Read-MC_ReadAnalogInputFB">MC_ReadAnalogInputFB</a></td><td>Reads an analog input of the robot controller.</td></tr>
<tr><td>ReadAnalogOutput</td><td><a href="FunctionBlocks-Read-MC_ReadAnalogOutputFB">MC_ReadAnalogOutputFB</a></td><td>Reads the current value of an analog output of the robot controller.</td></tr>
<tr><td>WriteAnalogOutput</td><td><a href="FunctionBlocks-Write-MC_WriteAnalogOutputFB">MC_WriteAnalogOutputFB</a></td><td>Writes an analog output of the robot controller.</td></tr>
<tr><td>MeasuringInput</td><td><a href="FunctionBlocks-Additional-MC_MeasuringInputFB">MC_MeasuringInputFB</a></td><td>Latches the robot position at an edge of a digital input (touch probe).</td></tr>
<tr><td>AbortMeasuringInput</td><td><a href="FunctionBlocks-Additional-MC_AbortMeasuringInputFB">MC_AbortMeasuringInputFB</a></td><td>Stops a measuring input that was started with MC_MeasuringInputFB before it has captured a position.</td></tr>
<tr><td>SetTriggerMotion</td><td><a href="FunctionBlocks-Trigger-MC_SetTriggerMotionFB">MC_SetTriggerMotionFB</a></td><td>Fires a trigger at a point of a motion, defined by distance, speed or time.</td></tr>
<tr><td>OpenBrake</td><td><a href="FunctionBlocks-Additional-MC_OpenBrakeFB">MC_OpenBrakeFB</a></td><td>Releases the brakes of selected axes while the block is enabled, e.g. to free a trapped part after a collision.</td></tr>
<tr><td>PathAccuracyMode</td><td><a href="FunctionBlocks-Additional-MC_PathAccuracyModeFB">MC_PathAccuracyModeFB</a></td><td>Runs the robot in a high path accuracy mode while the block is enabled.</td></tr>
<tr><td>AvoidSingularity</td><td><a href="FunctionBlocks-Additional-MC_AvoidSingularityFB">MC_AvoidSingularityFB</a></td><td>Chooses how the robot passes singular poses while the block is enabled.</td></tr>
<tr><td>ForceControl</td><td><a href="FunctionBlocks-ForceControl-MC_ForceControlFB">MC_ForceControlFB</a></td><td>Controls a force or torque at the tool while the robot moves or stands, e.g. for pressing or grinding.</td></tr>
<tr><td>ForceLimit</td><td><a href="FunctionBlocks-ForceControl-MC_ForceLimitFB">MC_ForceLimitFB</a></td><td>Limits the force or torque the robot applies during its motions while the block is enabled.</td></tr>
<tr><td>ReadActualForce</td><td><a href="FunctionBlocks-ForceControl-MC_ReadActualForceFB">MC_ReadActualForceFB</a></td><td>Reads the current force and torque at the tool.</td></tr>
<tr><td>BrakeTest</td><td><a href="FunctionBlocks-Additional-MC_BrakeTestFB">MC_BrakeTestFB</a></td><td>Runs the brake test of the robot and reports the result of every tested axis.</td></tr>
<tr><td>SoftSwitchTCP</td><td><a href="FunctionBlocks-Additional-MC_SoftSwitchTcpFB">MC_SoftSwitchTcpFB</a></td><td>Makes the standing robot compliant, so that it can be pushed by hand or by a part and stays where it is pushed.</td></tr>
<tr><td>CreateSpline</td><td><a href="FunctionBlocks-Spline-MC_CreateSplineFB">MC_CreateSplineFB</a></td><td>Creates a spline on the robot controller from points stored in the PLC.</td></tr>
<tr><td>DeleteSpline</td><td><a href="FunctionBlocks-Spline-MC_DeleteSplineFB">MC_DeleteSplineFB</a></td><td>Deletes a spline from the robot controller.</td></tr>
<tr><td>MoveSpline</td><td><a href="FunctionBlocks-Spline-MC_MoveSplineFB">MC_MoveSplineFB</a></td><td>Moves the robot along a spline created before.</td></tr>
<tr><td>DynamicSpline</td><td><a href="FunctionBlocks-Spline-MC_DynamicSplineFB">MC_DynamicSplineFB</a></td><td>Creates a spline and moves along it at the same time, so that points can be sent while the robot is moving.</td></tr>
<tr><td>LoadMeasurementAutomatic</td><td><a href="FunctionBlocks-Calculation-MC_LoadMeasurementAutomaticFB">MC_LoadMeasurementAutomaticFB</a></td><td>Lets the robot measure mass, centre of gravity and inertia of its load with a short measurement motion.</td></tr>
<tr><td>LoadMeasurementSequential</td><td><a href="FunctionBlocks-Calculation-MC_LoadMeasurementSequentialFB">MC_LoadMeasurementSequentialFB</a></td><td>Measures the load step by step in four poses chosen by the user.</td></tr>
<tr><td>CollisionDetection</td><td><a href="FunctionBlocks-Additional-MC_CollisionDetectionFB">MC_CollisionDetectionFB</a></td><td>Switches the collision detection of the robot on or off and sets its sensitivity.</td></tr>
<tr><td>FreeDrive</td><td><a href="FunctionBlocks-Additional-MC_FreeDriveFB">MC_FreeDriveFB</a></td><td>Lets an operator guide the robot by hand while the block is enabled (T1 external, enabling switch pressed).</td></tr>
<tr><td>UnitMeasurement</td><td><a href="FunctionBlocks-Additional-MC_UnitMeasurementFB">MC_UnitMeasurementFB</a></td><td>Measures a distance, a path length or a time on the robot controller between a start and a stop event.</td></tr>
<tr><td>ReadSafeReferencePosition</td><td><a href="FunctionBlocks-Additional-MC_ReadSafeReferencePositionFB">MC_ReadSafeReferencePositionFB</a></td><td>Reads one of the safe reference positions defined during the safety commissioning of the robot.</td></tr>
<tr><td>SafeReferencing</td><td><a href="FunctionBlocks-Additional-MC_SafeReferencingFB">MC_SafeReferencingFB</a></td><td>Moves the robot to a safe reference position so that the robot controller can validate the position.</td></tr>
</table>

