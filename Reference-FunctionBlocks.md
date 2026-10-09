# Function blocks

| Function block | Group | Profile | Description |
|---|---|---|---|
| [MC_AbortMeasuringInputFB](FunctionBlocks-Additional-MC_AbortMeasuringInputFB) | Additional | Optional | Abort triggering of Position, measuring input |
| [MC_ActivateNextCommandFB](FunctionBlocks-Additional-MC_ActivateNextCommandFB) | Additional | Extended | Cancel currently active move command and continue with the next buffered command |
| [MC_AvoidSingularityFB](FunctionBlocks-Additional-MC_AvoidSingularityFB) | Additional | Optional | Activate/Deactivate functionality to avoid singularities |
| [MC_BrakeTestFB](FunctionBlocks-Additional-MC_BrakeTestFB) | Additional | Optional | Activate robot cycle brake test and give feedback to PLC |
| [MC_CallSubprogramFB](FunctionBlocks-Additional-MC_CallSubprogramFB) | Additional | Extended | Call subprogram stored in RC from PLC |
| [MC_CollisionDetectionFB](FunctionBlocks-Additional-MC_CollisionDetectionFB) | Additional | Optional | Turn on/off the collision detection |
| [MC_ExchangeConfigurationFB](FunctionBlocks-Additional-MC_ExchangeConfigurationFB) | Additional | Core | Reads and writes specific configuration parameters on RC that are required for the RI to work |
| [MC_FreeDriveFB](FunctionBlocks-Additional-MC_FreeDriveFB) | Additional | Optional | Move the robot axes by hand |
| [MC_MeasuringInputFB](FunctionBlocks-Additional-MC_MeasuringInputFB) | Additional | Optional | Capture trigger Position, measuring input |
| [MC_OpenBrakeFB](FunctionBlocks-Additional-MC_OpenBrakeFB) | Additional | Optional | Release robot arm's brakes (Enable block, ST-FIX F42) |
| [MC_PathAccuracyModeFB](FunctionBlocks-Additional-MC_PathAccuracyModeFB) | Additional | Optional | Switch path mode between high and low accuracy |
| [MC_ReadCallSubprogramCyclicFB](FunctionBlocks-Additional-MC_ReadCallSubprogramCyclicFB) | Additional | Extended | Reads cyclic data of called subprogram |
| [MC_ShiftPositionFB](FunctionBlocks-Additional-MC_ShiftPositionFB) | Additional | Extended | Transform a defined position in space |
| [MC_SoftSwitchTcpFB](FunctionBlocks-Additional-MC_SoftSwitchTcpFB) | Additional | Optional | Push robot: Robot calculates opposite vector and moves slowly in that direction |
| [MC_StopSubprogramFB](FunctionBlocks-Additional-MC_StopSubprogramFB) | Additional |  | Stops an active subprogram |
| [MC_UnitMeasurementFB](FunctionBlocks-Additional-MC_UnitMeasurementFB) | Additional | Optional | Measure the length of objects in the cartesian space, execution time for specified section of a job or signal output time of a specified signal |
| [MC_WriteCallSubprogramCyclicFB](FunctionBlocks-Additional-MC_WriteCallSubprogramCyclicFB) | Additional | Extended | Writes cyclic data of called subprogram |
| [MC_MoveApproachDirectFB](FunctionBlocks-AdvancedMove-MC_MoveApproachDirectFB) | Advanced move | Optional | Direct Move to target position through auxiliary position defined by offset in all dimensions (movement to target posi tion PTP) |
| [MC_MoveApproachLinearFB](FunctionBlocks-AdvancedMove-MC_MoveApproachLinearFB) | Advanced move | Optional | Linear Move to target position through auxiliary position defined by offset in all dimensions (movement to target position linear) |
| [MC_MoveAxesRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveAxesRelativeFB) | Advanced move | Extended | Move all joints relative to actual joint position (Relative Joint PTP) |
| [MC_MoveCircularAbsoluteFB](FunctionBlocks-AdvancedMove-MC_MoveCircularAbsoluteFB) | Advanced move | Extended | Move the TCP to an absolute cartesian position (circular interpolation) |
| [MC_MoveCircularCamFB](FunctionBlocks-AdvancedMove-MC_MoveCircularCamFB) | Advanced move | Extended | Set a trigger in a defined position of a circular path. |
| [MC_MoveCircularRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveCircularRelativeFB) | Advanced move | Extended | Move the TCP relative to the actual cartesian position (circular interpolation) |
| [MC_MoveDepartDirectFB](FunctionBlocks-AdvancedMove-MC_MoveDepartDirectFB) | Advanced move | Optional | Direct Move from actual position to destination through auxiliary position defined by offset in all dimensions (movement to the target position PTP) |
| [MC_MoveDepartLinearFB](FunctionBlocks-AdvancedMove-MC_MoveDepartLinearFB) | Advanced move | Optional | Linear Move from actual position to destination through auxiliary position, defined by offset in all dimensions (movement to target position linear) |
| [MC_MoveDirectOffsetFB](FunctionBlocks-AdvancedMove-MC_MoveDirectOffsetFB) | Advanced move | Extended | Move the TCP relative to a reference cartesian position (PTPT interpolation) |
| [MC_MoveDirectRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveDirectRelativeFB) | Advanced move | Extended | Move Joints relative to relative cartesian position (Relative cartesian PTP) (Joint interpolated movement) |
| [MC_MoveLinearAbsoluteJFB](FunctionBlocks-AdvancedMove-MC_MoveLinearAbsoluteJFB) | Advanced move | Extended | Move TCP to an absolute joint position (linear interpolation) |
| [MC_MoveLinearCamFB](FunctionBlocks-AdvancedMove-MC_MoveLinearCamFB) | Advanced move | Extended | Set trigger in defined position of path (L = Linear Path) (cartesian) switch periphery. |
| [MC_MoveLinearOffsetFB](FunctionBlocks-AdvancedMove-MC_MoveLinearOffsetFB) | Advanced move | Extended | Move the TCP relative to a reference cartesian position (linear interpolation) |
| [MC_MoveLinearRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveLinearRelativeFB) | Advanced move | Extended | Move the TCP relative to the actual cartesian position (linear interpolation) |
| [MC_MovePickPlaceDirectFB](FunctionBlocks-AdvancedMove-MC_MovePickPlaceDirectFB) | Advanced move | Optional | Commands interpolated movement of robot arm on a partly undefined path from actual position |
| [MC_MovePickPlaceLinearFB](FunctionBlocks-AdvancedMove-MC_MovePickPlaceLinearFB) | Advanced move | Optional | Command several interpolated movement of robot arm on linear paths from actual position |
| [MC_ChangeSpeedOverrideFB](FunctionBlocks-BasicMove-MC_ChangeSpeedOverrideFB) | Basic move | Core | Change actual speed override |
| [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB) | Basic move | Core | Continue interrupted path |
| [MC_GroupInterruptFB](FunctionBlocks-BasicMove-MC_GroupInterruptFB) | Basic move | Core | Interrupt active movement, possible to continue movement |
| [MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB) | Basic move | Core | Jog robot manually |
| [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB) | Basic move | Core | Abort actual movement and delete buffer |
| [MC_MoveAxesAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB) | Basic move | Core | Move all joints to an absolute joint position (Absolute Joint PTP) |
| [MC_MoveDirectAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveDirectAbsoluteFB) | Basic move | Core | Move Joints to an absolute cartesian position (Absolute cartesian PTP) (Joint interpolated movement) |
| [MC_MoveLinearAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveLinearAbsoluteFB) | Basic move | Core | Move the TCP to an absolute cartesian position (linear interpolation) |
| [MC_ReturnToPrimaryFB](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB) | Basic move | Core | Return to path left during active interrupt |
| [MC_CalculateCartesianPositionFB](FunctionBlocks-Calculation-MC_CalculateCartesianPositionFB) | Calculation | Extended | Calculate cartesian position from existing cartesian position |
| [MC_CalculateForwardKinematicFB](FunctionBlocks-Calculation-MC_CalculateForwardKinematicFB) | Calculation | Extended | Calculate Forward Kinematic |
| [MC_CalculateFrameFB](FunctionBlocks-Calculation-MC_CalculateFrameFB) | Calculation | Extended | Calculate frame with three-point method |
| [MC_CalculateInverseKinematicFB](FunctionBlocks-Calculation-MC_CalculateInverseKinematicFB) | Calculation | Extended | Calculate Inverse Kinematic |
| [MC_CalculateToolFB](FunctionBlocks-Calculation-MC_CalculateToolFB) | Calculation | Extended | Calculate tool (TCP) with four-point method |
| [MC_LoadMeasurementAutomaticFB](FunctionBlocks-Calculation-MC_LoadMeasurementAutomaticFB) | Calculation | Optional | Automatic detection of load data |
| [MC_LoadMeasurementSequentialFB](FunctionBlocks-Calculation-MC_LoadMeasurementSequentialFB) | Calculation | Optional | Sequential detection of load data |
| [MC_ActivateConveyorTrackingFB](FunctionBlocks-ConveyorTracking-MC_ActivateConveyorTrackingFB) | Conveyor tracking | Optional | Activate conveyor tracking mode |
| [MC_ConfigureConveyorFB](FunctionBlocks-ConveyorTracking-MC_ConfigureConveyorFB) | Conveyor tracking | Optional | Configure conveyor parameters |
| [MC_RedefineTrackingPosFB](FunctionBlocks-ConveyorTracking-MC_RedefineTrackingPosFB) | Conveyor tracking | Optional | Redefine tracking position for conveyor tracking |
| [MC_SyncToConveyorFB](FunctionBlocks-ConveyorTracking-MC_SyncToConveyorFB) | Conveyor tracking | Optional | Synchronize robot with conveyor |
| [MC_ForceControlFB](FunctionBlocks-ForceControl-MC_ForceControlFB) | Force control | Optional | Enables the RC to apply user defined force/ torque through RA’s TCP movement |
| [MC_ForceLimitFB](FunctionBlocks-ForceControl-MC_ForceLimitFB) | Force control | Optional | Commands specified reaction from RA when defined force/torque detected |
| [MC_ReadActualForceFB](FunctionBlocks-ForceControl-MC_ReadActualForceFB) | Force control | Optional | Read actual force/torque at TCP |
| [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB) | General | Core | Enable/Disable robot into RA power state "Enabled" |
| [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB) | General | Core | Acknowledgement all pending errors |
| [MC_RestartControllerFB](FunctionBlocks-General-MC_RestartControllerFB) | General | Optional | Restart/reboot of the RC. |
| [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) | General | Core | Handles multiple mechanisms required for operation of the interface. For maximal performance, this FB must be called after the function FB's, so that the data can be written to the fieldbus in the same cycle as the start of FB occours |
| [MC_SetOperationModeFB](FunctionBlocks-General-MC_SetOperationModeFB) | General | Optional | Switch operation mode of RC (Automatic External, T1 External, T2 External) |
| [MC_SetSequenceFB](FunctionBlocks-General-MC_SetSequenceFB) | General | Core | Set active sequence |
| [MC_SwitchLanguageFB](FunctionBlocks-General-MC_SwitchLanguageFB) | General | Optional | Switch language of robot teach pendant from PLC |
| [MC_UserLoginFB](FunctionBlocks-General-MC_UserLoginFB) | General | Optional | Login on RC from PLC |
| [MC_ReadActualPositionCyclicFB](FunctionBlocks-Read-MC_ReadActualPositionCyclicFB) | Read | Core | Read the actual position cyclically |
| [MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB) | Read | Core | Read the actual position – TCP: X…RZ + config/Turn, … Joint: (J1…E6) |
| [MC_ReadActualTCPVelocityFB](FunctionBlocks-Read-MC_ReadActualTCPVelocityFB) | Read | Optional | Read actual TCP velocity |
| [MC_ReadAnalogInputFB](FunctionBlocks-Read-MC_ReadAnalogInputFB) | Read | Optional | Read analog input of RC |
| [MC_ReadDHParameterFB](FunctionBlocks-Read-MC_ReadDHParameterFB) | Read | Optional | Read DH (Denavit–Hartenberg) parameters of robot |
| [MC_ReadDigitalInputsFB](FunctionBlocks-Read-MC_ReadDigitalInputsFB) | Read | Extended | Read digital input and output group of RC |
| [MC_ReadDigitalOutputsFB](FunctionBlocks-Read-MC_ReadDigitalOutputsFB) | Read | Extended | Read digital output group of RC |
| [MC_ReadFrameDataFB](FunctionBlocks-Read-MC_ReadFrameDataFB) | Read | Core | Read content of selected user frame number |
| [MC_ReadIntegersFB](FunctionBlocks-Read-MC_ReadIntegersFB) | Read | Extended | Read integer values on RC |
| [MC_ReadLoadDataFB](FunctionBlocks-Read-MC_ReadLoadDataFB) | Read | Core | Read content of selected payload number |
| [MC_ReadMessagesFB](FunctionBlocks-Read-MC_ReadMessagesFB) | Read | Core | Read error codes of pending errors and move them into user data block "RobotData" |
| [MC_ReadRealsFB](FunctionBlocks-Read-MC_ReadRealsFB) | Read | Extended | Read real values on RC |
| [MC_ReadRobotDataFB](FunctionBlocks-Read-MC_ReadRobotDataFB) | Read | Core | Read robot-specific data from the RC |
| [MC_ReadRobotDefaultDynamicsFB](FunctionBlocks-Read-MC_ReadRobotDefaultDynamicsFB) | Read | Core | Read default values of dynamic parameters used by move commands |
| [MC_ReadRobotReferenceDynamicsFB](FunctionBlocks-Read-MC_ReadRobotReferenceDynamicsFB) | Read | Core | Read reference values of robot dynamics for path movement |
| [MC_ReadRobotSWLimitsFB](FunctionBlocks-Read-MC_ReadRobotSWLimitsFB) | Read | Core | Read actual software limits of the axes Positive and negative Limit of Joint J1…J6, E1…E6 |
| [MC_ReadSystemVariableFB](FunctionBlocks-Read-MC_ReadSystemVariableFB) | Read | Extended | Read specific parameter of the robot |
| [MC_ReadToolDataFB](FunctionBlocks-Read-MC_ReadToolDataFB) | Read | Core | Read content of selected tool number |
| [MC_SearchHardStopFB](FunctionBlocks-SearchHardstop-MC_SearchHardStopFB) | Search hard stop | Optional | Move robot into contact with obstruction (mechanical Limit) and hold it in this position |
| [MC_SearchHardStopJFB](FunctionBlocks-SearchHardstop-MC_SearchHardStopJFB) | Search hard stop | Optional | Move robot into contact with obstruction (mechanical Limit) and hold it in this position |
| [MC_CreateSplineFB](FunctionBlocks-Spline-MC_CreateSplineFB) | Spline | Optional | Create spline on RC from positions stored in PLC |
| [MC_DeleteSplineFB](FunctionBlocks-Spline-MC_DeleteSplineFB) | Spline | Optional | Delete spline previously created on RC |
| [MC_DynamicSplineFB](FunctionBlocks-Spline-MC_DynamicSplineFB) | Spline | Optional | Create and move spline on RC simultaneously |
| [MC_MoveSplineFB](FunctionBlocks-Spline-MC_MoveSplineFB) | Spline | Optional | Move spline previously created on RC |
| [MC_MoveSuperImposedDynamicFB](FunctionBlocks-SuperImposing-MC_MoveSuperImposedDynamicFB) | Superimposing | Optional | Activate superimposed motion of TCP to defined motion |
| [MC_MoveSuperImposedFB](FunctionBlocks-SuperImposing-MC_MoveSuperImposedFB) | Superimposing | Optional | Activate superimposed motion of TCP to defined motion |
| [MC_ReactAtTriggerFB](FunctionBlocks-Trigger-MC_ReactAtTriggerFB) | Trigger | Extended | "Action" that initiates specified events when triggered |
| [MC_SetTriggerErrorFB](FunctionBlocks-Trigger-MC_SetTriggerErrorFB) | Trigger | Extended | Trigger "Actions" based on incoming error event |
| [MC_SetTriggerLimitFB](FunctionBlocks-Trigger-MC_SetTriggerLimitFB) | Trigger | Extended | Trigger "Actions" based on physical events (e.g. force limit reached) |
| [MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB) | Trigger | Optional | Trigger an action based on a motion related parameter (e.g. progress of trajectory) |
| [MC_SetTriggerRegisterFB](FunctionBlocks-Trigger-MC_SetTriggerRegisterFB) | Trigger | Extended | Trigger "Actions" based on I/O related events (e.g. change of DI’s state) |
| [MC_SetTriggerUserFB](FunctionBlocks-Trigger-MC_SetTriggerUserFB) | Trigger | Extended | Trigger "Actions" based on physical events (e.g. force limit reached) |
| [MC_WaitForTriggerFB](FunctionBlocks-Trigger-MC_WaitForTriggerFB) | Trigger | Extended | Wait to process next command in sequence until trigger signal is received |
| [MC_WaitTimeFB](FunctionBlocks-Trigger-MC_WaitTimeFB) | Trigger | Extended | Set wait command between motion commands |
| [MC_ActivateWorkAreaFB](FunctionBlocks-WorkAreas-MC_ActivateWorkAreaFB) | Work areas | Optional | Enable/Disable work areas of RC and check if TCP is inside/outside of active work area |
| [MC_MonitorWorkAreaFB](FunctionBlocks-WorkAreas-MC_MonitorWorkAreaFB) | Work areas | Optional | Monitor enabled work areas |
| [MC_ReadWorkAreaFB](FunctionBlocks-WorkAreas-MC_ReadWorkAreaFB) | Work areas | Optional | Read configuration of defined work areas |
| [MC_WriteWorkAreaFB](FunctionBlocks-WorkAreas-MC_WriteWorkAreaFB) | Work areas | Optional | Define work area |
| [MC_WriteAnalogOutputFB](FunctionBlocks-Write-MC_WriteAnalogOutputFB) | Write | Optional | Write analog output of RC |
| [MC_WriteDigitalOutputsFB](FunctionBlocks-Write-MC_WriteDigitalOutputsFB) | Write | Extended | Write digital output group of RC |
| [MC_WriteFrameDataFB](FunctionBlocks-Write-MC_WriteFrameDataFB) | Write | Core | Change configuration of selected user frame number |
| [MC_WriteIntegersFB](FunctionBlocks-Write-MC_WriteIntegersFB) | Write | Extended | Write integer values on RC |
| [MC_WriteLoadDataFB](FunctionBlocks-Write-MC_WriteLoadDataFB) | Write | Core | Change configuration of selected payload number |
| [MC_WriteRealsFB](FunctionBlocks-Write-MC_WriteRealsFB) | Write | Extended | Write real values on RC |
| [MC_WriteRobotDefaultDynamicsFB](FunctionBlocks-Write-MC_WriteRobotDefaultDynamicsFB) | Write | Core | Write default values of dynamic parameters used by move commands |
| [MC_WriteRobotReferenceDynamicsFB](FunctionBlocks-Write-MC_WriteRobotReferenceDynamicsFB) | Write | Core | Write reference values of robot dynamics for path movement |
| [MC_WriteRobotSWLimitsFB](FunctionBlocks-Write-MC_WriteRobotSWLimitsFB) | Write | Optional | Change robot limits of robot axes (degree) |
| [MC_WriteSystemVariableFB](FunctionBlocks-Write-MC_WriteSystemVariableFB) | Write | Extended | Write specific parameter of the robot |
| [MC_WriteToolDataFB](FunctionBlocks-Write-MC_WriteToolDataFB) | Write | Core | Change configuration of selected tool number |
