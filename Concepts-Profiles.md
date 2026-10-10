# Profiles

Not every robot can do everything. The SRCI specification therefore groups the functions into
**profiles**. A robot vendor states which profile its interpreter supports; the library learns at
start-up which functions the robot really offers (`AxesGroup.State.RobotData.RCSupportedFunctions`,
read during the initialization of [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB)).

| Profile | Meaning |
|---|---|
| **Core** | The minimum every SRCI robot supports: initialization, enabling, the basic motions (axes, direct, linear), jogging, stopping, interrupting, reading and writing tools, frames and loads, messages. |
| **Extended** | Everything of Core plus relative and offset motions, circles, digital I/O and registers, triggers, kinematic calculations and subprograms. |
| **Optional** | Single functions a vendor may offer in addition: work areas, conveyor tracking, force control, splines, superimposed motions, measuring inputs and more. |

A block whose function the robot does not support ends with an error of the library before
anything is sent. Within a supported function, single parameter values can still be optional
(column *M/O* of the parameter tables).

<a id="core"></a>

## Core

| Function<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Block<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| RobotTask | [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) | Handles multiple mechanisms required for operation of the interface. For maximal performance, this FB must be called after the function FB's, so that the data can be written to the fieldbus in the same cycle as the start of FB occours |
| ReadRobotData | [MC_ReadRobotDataFB](FunctionBlocks-Read-MC_ReadRobotDataFB) | Read robot-specific data from the RC |
| EnableRobot | [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB) | Enable/Disable robot into RA power state "Enabled" |
| GroupReset | [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB) | Acknowledgement all pending errors |
| ReadActualPosition | [MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB) | Read the actual position – TCP: X…RZ + config/Turn, … Joint: (J1…E6) |
| ReadActualPositionCyclic | [MC_ReadActualPositionCyclicFB](FunctionBlocks-Read-MC_ReadActualPositionCyclicFB) | Read the actual position cyclically |
| ExchangeConfiguration | [MC_ExchangeConfigurationFB](FunctionBlocks-Additional-MC_ExchangeConfigurationFB) | Reads and writes specific configuration parameters on RC that are required for the RI to work |
| SetSequence | [MC_SetSequenceFB](FunctionBlocks-General-MC_SetSequenceFB) | Set active sequence |
| ChangeSpeedOverride | [MC_ChangeSpeedOverrideFB](FunctionBlocks-BasicMove-MC_ChangeSpeedOverrideFB) | Change actual speed override |
| ReadMessages | [MC_ReadMessagesFB](FunctionBlocks-Read-MC_ReadMessagesFB) | Read error codes of pending errors and move them into user data block "RobotData" |
| CreateServerLog | *not in the library yet* |  |
| ReadServerLog | *not in the library yet* |  |
| CreateClientLog | *not in the library yet* |  |
| ReadClientLog | *not in the library yet* |  |
| ReadRobotReferenceDynamics | [MC_ReadRobotReferenceDynamicsFB](FunctionBlocks-Read-MC_ReadRobotReferenceDynamicsFB) | Read reference values of robot dynamics for path movement |
| WriteFrameData | [MC_WriteFrameDataFB](FunctionBlocks-Write-MC_WriteFrameDataFB) | Change configuration of selected user frame number |
| WriteToolData | [MC_WriteToolDataFB](FunctionBlocks-Write-MC_WriteToolDataFB) | Change configuration of selected tool number |
| WriteLoadData | [MC_WriteLoadDataFB](FunctionBlocks-Write-MC_WriteLoadDataFB) | Change configuration of selected payload number |
| WriteRobotReferenceDynamics | [MC_WriteRobotReferenceDynamicsFB](FunctionBlocks-Write-MC_WriteRobotReferenceDynamicsFB) | Write reference values of robot dynamics for path movement |
| WriteRobotDefaultDynamics | [MC_WriteRobotDefaultDynamicsFB](FunctionBlocks-Write-MC_WriteRobotDefaultDynamicsFB) | Write default values of dynamic parameters used by move commands |
| ReadRobotDefaultDynamics | [MC_ReadRobotDefaultDynamicsFB](FunctionBlocks-Read-MC_ReadRobotDefaultDynamicsFB) | Read default values of dynamic parameters used by move commands |
| ReadFrameData | [MC_ReadFrameDataFB](FunctionBlocks-Read-MC_ReadFrameDataFB) | Read content of selected user frame number |
| ReadToolData | [MC_ReadToolDataFB](FunctionBlocks-Read-MC_ReadToolDataFB) | Read content of selected tool number |
| ReadLoadData | [MC_ReadLoadDataFB](FunctionBlocks-Read-MC_ReadLoadDataFB) | Read content of selected payload number |
| ReadRobotSWLimits | [MC_ReadRobotSWLimitsFB](FunctionBlocks-Read-MC_ReadRobotSWLimitsFB) | Read actual software limits of the axes Positive and negative Limit of Joint J1…J6, E1…E6 |
| GroupJog | [MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB) | Jog robot manually |
| MoveLinearAbsolute | [MC_MoveLinearAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveLinearAbsoluteFB) | Move the TCP to an absolute cartesian position (linear interpolation) |
| MoveDirectAbsolute | [MC_MoveDirectAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveDirectAbsoluteFB) | Move Joints to an absolute cartesian position (Absolute cartesian PTP) (Joint interpolated movement) |
| MoveAxesAbsolute | [MC_MoveAxesAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB) | Move all joints to an absolute joint position (Absolute Joint PTP) |
| GroupStop | [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB) | Abort actual movement and delete buffer |
| GroupInterrupt | [MC_GroupInterruptFB](FunctionBlocks-BasicMove-MC_GroupInterruptFB) | Interrupt active movement, possible to continue movement |
| GroupContinue | [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB) | Continue interrupted path |
| ReturnToPrimary | [MC_ReturnToPrimaryFB](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB) | Return to path left during active interrupt |

<a id="extended"></a>

## Extended

| Function<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Block<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| MoveLinearRelative | [MC_MoveLinearRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveLinearRelativeFB) | Move the TCP relative to the actual cartesian position (linear interpolation) |
| MoveDirectRelative | [MC_MoveDirectRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveDirectRelativeFB) | Move Joints relative to relative cartesian position (Relative cartesian PTP) (Joint interpolated movement) |
| MoveAxesRelative | [MC_MoveAxesRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveAxesRelativeFB) | Move all joints relative to actual joint position (Relative Joint PTP) |
| MoveLinearAbsoluteJ | [MC_MoveLinearAbsoluteJFB](FunctionBlocks-AdvancedMove-MC_MoveLinearAbsoluteJFB) | Move TCP to an absolute joint position (linear interpolation) |
| MoveCircularAbsolute | [MC_MoveCircularAbsoluteFB](FunctionBlocks-AdvancedMove-MC_MoveCircularAbsoluteFB) | Move the TCP to an absolute cartesian position (circular interpolation) |
| MoveCircularRelative | [MC_MoveCircularRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveCircularRelativeFB) | Move the TCP relative to the actual cartesian position (circular interpolation) |
| MoveLinearOffset | [MC_MoveLinearOffsetFB](FunctionBlocks-AdvancedMove-MC_MoveLinearOffsetFB) | Move the TCP relative to a reference cartesian position (linear interpolation) |
| MoveDirectOffset | [MC_MoveDirectOffsetFB](FunctionBlocks-AdvancedMove-MC_MoveDirectOffsetFB) | Move the TCP relative to a reference cartesian position (PTPT interpolation) |
| WaitTime | [MC_WaitTimeFB](FunctionBlocks-Trigger-MC_WaitTimeFB) | Set wait command between motion commands |
| ReadDigitalInputs | [MC_ReadDigitalInputsFB](FunctionBlocks-Read-MC_ReadDigitalInputsFB) | Read digital input and output group of RC |
| ReadDigitalOutputs | [MC_ReadDigitalOutputsFB](FunctionBlocks-Read-MC_ReadDigitalOutputsFB) | Read digital output group of RC |
| WriteDigitalOutputs | [MC_WriteDigitalOutputsFB](FunctionBlocks-Write-MC_WriteDigitalOutputsFB) | Write digital output group of RC |
| ReadIntegers | [MC_ReadIntegersFB](FunctionBlocks-Read-MC_ReadIntegersFB) | Read integer values on RC |
| ReadReals | [MC_ReadRealsFB](FunctionBlocks-Read-MC_ReadRealsFB) | Read real values on RC |
| WriteIntegers | [MC_WriteIntegersFB](FunctionBlocks-Write-MC_WriteIntegersFB) | Write integer values on RC |
| WriteReals | [MC_WriteRealsFB](FunctionBlocks-Write-MC_WriteRealsFB) | Write real values on RC |
| MoveLinearCam | [MC_MoveLinearCamFB](FunctionBlocks-AdvancedMove-MC_MoveLinearCamFB) | Set trigger in defined position of path (L = Linear Path) (cartesian) switch periphery. |
| MoveDirectCam | *not in the library yet* |  |
| MoveCircularCam | [MC_MoveCircularCamFB](FunctionBlocks-AdvancedMove-MC_MoveCircularCamFB) | Set a trigger in a defined position of a circular path. |
| SetTriggerRegister | [MC_SetTriggerRegisterFB](FunctionBlocks-Trigger-MC_SetTriggerRegisterFB) | Trigger "Actions" based on I/O related events (e.g. change of DI’s state) |
| SetTriggerLimit | [MC_SetTriggerLimitFB](FunctionBlocks-Trigger-MC_SetTriggerLimitFB) | Trigger "Actions" based on physical events (e.g. force limit reached) |
| SetTriggerUser | [MC_SetTriggerUserFB](FunctionBlocks-Trigger-MC_SetTriggerUserFB) | Trigger "Actions" based on physical events (e.g. force limit reached) |
| SetTriggerError | [MC_SetTriggerErrorFB](FunctionBlocks-Trigger-MC_SetTriggerErrorFB) | Trigger "Actions" based on incoming error event |
| ReactAtTrigger | [MC_ReactAtTriggerFB](FunctionBlocks-Trigger-MC_ReactAtTriggerFB) | "Action" that initiates specified events when triggered |
| WaitForTrigger | [MC_WaitForTriggerFB](FunctionBlocks-Trigger-MC_WaitForTriggerFB) | Wait to process next command in sequence until trigger signal is received |
| ReadSystemVariable | [MC_ReadSystemVariableFB](FunctionBlocks-Read-MC_ReadSystemVariableFB) | Read specific parameter of the robot |
| WriteSystemVariable | [MC_WriteSystemVariableFB](FunctionBlocks-Write-MC_WriteSystemVariableFB) | Write specific parameter of the robot |
| CalculateForwardKinematic | [MC_CalculateForwardKinematicFB](FunctionBlocks-Calculation-MC_CalculateForwardKinematicFB) | Calculate Forward Kinematic |
| CalculateInverseKinematic | [MC_CalculateInverseKinematicFB](FunctionBlocks-Calculation-MC_CalculateInverseKinematicFB) | Calculate Inverse Kinematic |
| CalculateCartesianPosition | [MC_CalculateCartesianPositionFB](FunctionBlocks-Calculation-MC_CalculateCartesianPositionFB) | Calculate cartesian position from existing cartesian position |
| CalculateTool | [MC_CalculateToolFB](FunctionBlocks-Calculation-MC_CalculateToolFB) | Calculate tool (TCP) with four-point method |
| CalculateFrame | [MC_CalculateFrameFB](FunctionBlocks-Calculation-MC_CalculateFrameFB) | Calculate frame with three-point method |
| ActivateNextCommand | [MC_ActivateNextCommandFB](FunctionBlocks-Additional-MC_ActivateNextCommandFB) | Cancel currently active move command and continue with the next buffered command |
| ShiftPosition | [MC_ShiftPositionFB](FunctionBlocks-Additional-MC_ShiftPositionFB) | Transform a defined position in space |
| CallSubprogram | [MC_CallSubprogramFB](FunctionBlocks-Additional-MC_CallSubprogramFB) | Call subprogram stored in RC from PLC |
| WriteCallSubprogramCyclic | [MC_WriteCallSubprogramCyclicFB](FunctionBlocks-Additional-MC_WriteCallSubprogramCyclicFB) | Writes cyclic data of called subprogram |
| ReadCallSubprogramCyclic | [MC_ReadCallSubprogramCyclicFB](FunctionBlocks-Additional-MC_ReadCallSubprogramCyclicFB) | Reads cyclic data of called subprogram |

<a id="optional"></a>

## Optional

| Function<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Block<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| ReadDHParameter | [MC_ReadDHParameterFB](FunctionBlocks-Read-MC_ReadDHParameterFB) | Read DH (Denavit–Hartenberg) parameters of robot |
| RestartController | [MC_RestartControllerFB](FunctionBlocks-General-MC_RestartControllerFB) | Restart/reboot of the RC. |
| ReadActualTCPVelocity | [MC_ReadActualTCPVelocityFB](FunctionBlocks-Read-MC_ReadActualTCPVelocityFB) | Read actual TCP velocity |
| UserLogin | [MC_UserLoginFB](FunctionBlocks-General-MC_UserLoginFB) | Login on RC from PLC |
| SwitchLanguage | [MC_SwitchLanguageFB](FunctionBlocks-General-MC_SwitchLanguageFB) | Switch language of robot teach pendant from PLC |
| WriteRobotSWLimits | [MC_WriteRobotSWLimitsFB](FunctionBlocks-Write-MC_WriteRobotSWLimitsFB) | Change robot limits of robot axes (degree) |
| SetOperationMode | [MC_SetOperationModeFB](FunctionBlocks-General-MC_SetOperationModeFB) | Switch operation mode of RC (Automatic External, T1 External, T2 External) |
| ReadWorkArea | [MC_ReadWorkAreaFB](FunctionBlocks-WorkAreas-MC_ReadWorkAreaFB) | Read configuration of defined work areas |
| WriteWorkArea | [MC_WriteWorkAreaFB](FunctionBlocks-WorkAreas-MC_WriteWorkAreaFB) | Define work area |
| ActivateWorkArea | [MC_ActivateWorkAreaFB](FunctionBlocks-WorkAreas-MC_ActivateWorkAreaFB) | Enable/Disable work areas of RC and check if TCP is inside/outside of active work area |
| MonitorWorkArea | [MC_MonitorWorkAreaFB](FunctionBlocks-WorkAreas-MC_MonitorWorkAreaFB) | Monitor enabled work areas |
| MoveApproachLinear | [MC_MoveApproachLinearFB](FunctionBlocks-AdvancedMove-MC_MoveApproachLinearFB) | Linear Move to target position through auxiliary position defined by offset in all dimensions (movement to target position linear) |
| MoveDepartLinear | [MC_MoveDepartLinearFB](FunctionBlocks-AdvancedMove-MC_MoveDepartLinearFB) | Linear Move from actual position to destination through auxiliary position, defined by offset in all dimensions (movement to target position linear) |
| MoveApproachDirect | [MC_MoveApproachDirectFB](FunctionBlocks-AdvancedMove-MC_MoveApproachDirectFB) | Direct Move to target position through auxiliary position defined by offset in all dimensions (movement to target posi tion PTP) |
| MoveDepartDirect | [MC_MoveDepartDirectFB](FunctionBlocks-AdvancedMove-MC_MoveDepartDirectFB) | Direct Move from actual position to destination through auxiliary position defined by offset in all dimensions (movement to the target position PTP) |
| SearchHardStop | [MC_SearchHardStopFB](FunctionBlocks-SearchHardstop-MC_SearchHardStopFB) | Move robot into contact with obstruction (mechanical Limit) and hold it in this position |
| SearchHardStopJ | [MC_SearchHardStopJFB](FunctionBlocks-SearchHardstop-MC_SearchHardStopJFB) | Move robot into contact with obstruction (mechanical Limit) and hold it in this position |
| MovePickPlaceLinear | [MC_MovePickPlaceLinearFB](FunctionBlocks-AdvancedMove-MC_MovePickPlaceLinearFB) | Command several interpolated movement of robot arm on linear paths from actual position |
| MovePickPlaceDirect | [MC_MovePickPlaceDirectFB](FunctionBlocks-AdvancedMove-MC_MovePickPlaceDirectFB) | Commands interpolated movement of robot arm on a partly undefined path from actual position |
| ActivateConveyorTracking | [MC_ActivateConveyorTrackingFB](FunctionBlocks-ConveyorTracking-MC_ActivateConveyorTrackingFB) | Activate conveyor tracking mode |
| RedefineTrackingPos | [MC_RedefineTrackingPosFB](FunctionBlocks-ConveyorTracking-MC_RedefineTrackingPosFB) | Redefine tracking position for conveyor tracking |
| SyncToConveyor | [MC_SyncToConveyorFB](FunctionBlocks-ConveyorTracking-MC_SyncToConveyorFB) | Synchronize robot with conveyor |
| ConfigureConveyor | [MC_ConfigureConveyorFB](FunctionBlocks-ConveyorTracking-MC_ConfigureConveyorFB) | Configure conveyor parameters |
| MoveSuperImposed | [MC_MoveSuperImposedFB](FunctionBlocks-SuperImposing-MC_MoveSuperImposedFB) | Activate superimposed motion of TCP to defined motion |
| MoveSuperImposedDynamic | [MC_MoveSuperImposedDynamicFB](FunctionBlocks-SuperImposing-MC_MoveSuperImposedDynamicFB) | Activate superimposed motion of TCP to defined motion |
| ReadAnalogInput | [MC_ReadAnalogInputFB](FunctionBlocks-Read-MC_ReadAnalogInputFB) | Read analog input of RC |
| ReadAnalogOutput | *not in the library yet* |  |
| WriteAnalogOutput | [MC_WriteAnalogOutputFB](FunctionBlocks-Write-MC_WriteAnalogOutputFB) | Write analog output of RC |
| MeasuringInput | [MC_MeasuringInputFB](FunctionBlocks-Additional-MC_MeasuringInputFB) | Capture trigger Position, measuring input |
| AbortMeasuringInput | [MC_AbortMeasuringInputFB](FunctionBlocks-Additional-MC_AbortMeasuringInputFB) | Abort triggering of Position, measuring input |
| SetTriggerMotion | [MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB) | Trigger an action based on a motion related parameter (e.g. progress of trajectory) |
| OpenBrake | [MC_OpenBrakeFB](FunctionBlocks-Additional-MC_OpenBrakeFB) | Release robot arm's brakes (Enable block, ST-FIX F42) |
| PathAccuracyMode | [MC_PathAccuracyModeFB](FunctionBlocks-Additional-MC_PathAccuracyModeFB) | Switch path mode between high and low accuracy |
| AvoidSingularity | [MC_AvoidSingularityFB](FunctionBlocks-Additional-MC_AvoidSingularityFB) | Activate/Deactivate functionality to avoid singularities |
| ForceControl | [MC_ForceControlFB](FunctionBlocks-ForceControl-MC_ForceControlFB) | Enables the RC to apply user defined force/ torque through RA’s TCP movement |
| ForceLimit | [MC_ForceLimitFB](FunctionBlocks-ForceControl-MC_ForceLimitFB) | Commands specified reaction from RA when defined force/torque detected |
| ReadActualForce | [MC_ReadActualForceFB](FunctionBlocks-ForceControl-MC_ReadActualForceFB) | Read actual force/torque at TCP |
| BrakeTest | [MC_BrakeTestFB](FunctionBlocks-Additional-MC_BrakeTestFB) | Activate robot cycle brake test and give feedback to PLC |
| SoftSwitchTCP | [MC_SoftSwitchTcpFB](FunctionBlocks-Additional-MC_SoftSwitchTcpFB) | Push robot: Robot calculates opposite vector and moves slowly in that direction |
| CreateSpline | [MC_CreateSplineFB](FunctionBlocks-Spline-MC_CreateSplineFB) | Create spline on RC from positions stored in PLC |
| DeleteSpline | [MC_DeleteSplineFB](FunctionBlocks-Spline-MC_DeleteSplineFB) | Delete spline previously created on RC |
| MoveSpline | [MC_MoveSplineFB](FunctionBlocks-Spline-MC_MoveSplineFB) | Move spline previously created on RC |
| DynamicSpline | [MC_DynamicSplineFB](FunctionBlocks-Spline-MC_DynamicSplineFB) | Create and move spline on RC simultaneously |
| LoadMeasurementAutomatic | [MC_LoadMeasurementAutomaticFB](FunctionBlocks-Calculation-MC_LoadMeasurementAutomaticFB) | Automatic detection of load data |
| LoadMeasurementSequential | [MC_LoadMeasurementSequentialFB](FunctionBlocks-Calculation-MC_LoadMeasurementSequentialFB) | Sequential detection of load data |
| CollisionDetection | [MC_CollisionDetectionFB](FunctionBlocks-Additional-MC_CollisionDetectionFB) | Turn on/off the collision detection |
| FreeDrive | [MC_FreeDriveFB](FunctionBlocks-Additional-MC_FreeDriveFB) | Move the robot axes by hand |
| UnitMeasurement | [MC_UnitMeasurementFB](FunctionBlocks-Additional-MC_UnitMeasurementFB) | Measure the length of objects in the cartesian space, execution time for specified section of a job or signal output time of a specified signal |
| ReadSafeReferencePosition | *not in the library yet* |  |
| SafeReferencing | *not in the library yet* |  |

