# Function blocks

| Function block | Group | Profile | Description |
|---|---|---|---|
| [MC_AbortMeasuringInputFB](FunctionBlocks-Additional-MC_AbortMeasuringInputFB) | Additional | Optional | Stops a measuring input that was started with MC_MeasuringInputFB before it has captured a position. |
| [MC_ActivateNextCommandFB](FunctionBlocks-Additional-MC_ActivateNextCommandFB) | Additional | Extended | Ends the active motion at once and lets the robot continue with the next command in the buffer. |
| [MC_AvoidSingularityFB](FunctionBlocks-Additional-MC_AvoidSingularityFB) | Additional | Optional | Chooses how the robot passes singular poses while the block is enabled. |
| [MC_BrakeTestFB](FunctionBlocks-Additional-MC_BrakeTestFB) | Additional | Optional | Runs the brake test of the robot and reports the result of every tested axis. |
| [MC_CallSubprogramFB](FunctionBlocks-Additional-MC_CallSubprogramFB) | Additional | Extended | Starts a program of the robot vendor on the robot controller and exchanges data with it. |
| [MC_CollisionDetectionFB](FunctionBlocks-Additional-MC_CollisionDetectionFB) | Additional | Optional | Switches the collision detection of the robot on or off and sets its sensitivity. |
| [MC_ExchangeConfigurationFB](FunctionBlocks-Additional-MC_ExchangeConfigurationFB) | Additional | Core | Exchanges the basic configuration between PLC and robot controller during the start of the interface; used by the RobotTask. |
| [MC_FreeDriveFB](FunctionBlocks-Additional-MC_FreeDriveFB) | Additional | Optional | Lets an operator guide the robot by hand while the block is enabled (T1 external, enabling switch pressed). |
| [MC_MeasuringInputFB](FunctionBlocks-Additional-MC_MeasuringInputFB) | Additional | Optional | Latches the robot position at an edge of a digital input (touch probe). |
| [MC_OpenBrakeFB](FunctionBlocks-Additional-MC_OpenBrakeFB) | Additional | Optional | Releases the brakes of selected axes while the block is enabled, e.g. to free a trapped part after a collision. |
| [MC_PathAccuracyModeFB](FunctionBlocks-Additional-MC_PathAccuracyModeFB) | Additional | Optional | Runs the robot in a high path accuracy mode while the block is enabled. |
| [MC_ReadCallSubprogramCyclicFB](FunctionBlocks-Additional-MC_ReadCallSubprogramCyclicFB) | Additional | Extended | Reads the cyclic data that a running subprogram sends to the PLC. |
| [MC_ReadSafeReferencePositionFB](FunctionBlocks-Additional-MC_ReadSafeReferencePositionFB) | Additional | Optional | Reads one of the safe reference positions defined during the safety commissioning of the robot. |
| [MC_SafeReferencingFB](FunctionBlocks-Additional-MC_SafeReferencingFB) | Additional | Optional | Moves the robot to a safe reference position so that the robot controller can validate the position. |
| [MC_ShiftPositionFB](FunctionBlocks-Additional-MC_ShiftPositionFB) | Additional | Extended | Lets the robot controller mirror, rotate or shift a position without moving the robot. |
| [MC_SoftSwitchTcpFB](FunctionBlocks-Additional-MC_SoftSwitchTcpFB) | Additional | Optional | Makes the standing robot compliant, so that it can be pushed by hand or by a part and stays where it is pushed. |
| [MC_StopSubprogramFB](FunctionBlocks-Additional-MC_StopSubprogramFB) | Additional |  | Stops a running subprogram of the robot controller. |
| [MC_UnitMeasurementFB](FunctionBlocks-Additional-MC_UnitMeasurementFB) | Additional | Optional | Measures a distance, a path length or a time on the robot controller between a start and a stop event. |
| [MC_WriteCallSubprogramCyclicFB](FunctionBlocks-Additional-MC_WriteCallSubprogramCyclicFB) | Additional | Extended | Sends cyclic data from the PLC to a running subprogram. |
| [MC_MoveApproachDirectFB](FunctionBlocks-AdvancedMove-MC_MoveApproachDirectFB) | Advanced move | Optional | Moves point-to-point to an auxiliary point next to the target (target plus offset) and then straight to the target, e.g. to approach a part. |
| [MC_MoveApproachLinearFB](FunctionBlocks-AdvancedMove-MC_MoveApproachLinearFB) | Advanced move | Optional | Moves on straight lines to an auxiliary point next to the target (target plus offset) and then to the target, e.g. to approach a part. |
| [MC_MoveAxesRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveAxesRelativeFB) | Advanced move | Extended | Moves the joints by given angles relative to their current position. |
| [MC_MoveCircularAbsoluteFB](FunctionBlocks-AdvancedMove-MC_MoveCircularAbsoluteFB) | Advanced move | Extended | Moves the tool on a circular arc through an auxiliary point to a Cartesian target. |
| [MC_MoveCircularCamFB](FunctionBlocks-AdvancedMove-MC_MoveCircularCamFB) | Advanced move | Extended | Moves on a circular arc and switches a digital output byte at a defined point of the arc. |
| [MC_MoveCircularRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveCircularRelativeFB) | Advanced move | Extended | Moves the tool on a circular arc whose auxiliary point and end point are given relative to the current position. |
| [MC_MoveDepartDirectFB](FunctionBlocks-AdvancedMove-MC_MoveDepartDirectFB) | Advanced move | Optional | Moves away from the current position by an offset and then point-to-point to the target, e.g. to leave a part. |
| [MC_MoveDepartLinearFB](FunctionBlocks-AdvancedMove-MC_MoveDepartLinearFB) | Advanced move | Optional | Moves on straight lines away from the current position by an offset and then to the target, e.g. to leave a part. |
| [MC_MoveDirectCamFB](FunctionBlocks-AdvancedMove-MC_MoveDirectCamFB) | Advanced move | Extended | Moves point to point to a Cartesian position and switches a digital output byte at a defined point of the path. |
| [MC_MoveDirectOffsetFB](FunctionBlocks-AdvancedMove-MC_MoveDirectOffsetFB) | Advanced move | Extended | Moves joint-interpolated to a reference position plus an offset. |
| [MC_MoveDirectRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveDirectRelativeFB) | Advanced move | Extended | Moves joint-interpolated to a Cartesian position given relative to the current position. |
| [MC_MoveLinearAbsoluteJFB](FunctionBlocks-AdvancedMove-MC_MoveLinearAbsoluteJFB) | Advanced move | Extended | Moves the tool on a straight line to a target that is given as joint position. |
| [MC_MoveLinearCamFB](FunctionBlocks-AdvancedMove-MC_MoveLinearCamFB) | Advanced move | Extended | Moves on a straight line and switches a digital output byte at a defined point of the path. |
| [MC_MoveLinearOffsetFB](FunctionBlocks-AdvancedMove-MC_MoveLinearOffsetFB) | Advanced move | Extended | Moves on a straight line to a reference position plus an offset. |
| [MC_MoveLinearRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveLinearRelativeFB) | Advanced move | Extended | Moves the tool on a straight line by a distance relative to the current position. |
| [MC_MovePickPlaceDirectFB](FunctionBlocks-AdvancedMove-MC_MovePickPlaceDirectFB) | Advanced move | Optional | Moves away from the current position, point-to-point to an auxiliary point next to the target and straight to the target, in one command – as needed to pick or place a part. |
| [MC_MovePickPlaceLinearFB](FunctionBlocks-AdvancedMove-MC_MovePickPlaceLinearFB) | Advanced move | Optional | Moves away from the current position, to an auxiliary point next to the target and to the target on straight lines, in one command – as needed to pick or place a part. |
| [MC_ChangeSpeedOverrideFB](FunctionBlocks-BasicMove-MC_ChangeSpeedOverrideFB) | Basic move | Core | Changes the speed override of the robot while it is moving. |
| [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB) | Basic move | Core | Resumes motions that were interrupted with MC_GroupInterruptFB. |
| [MC_GroupInterruptFB](FunctionBlocks-BasicMove-MC_GroupInterruptFB) | Basic move | Core | Stops the robot on its path so that the interrupted motions can be resumed later. |
| [MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB) | Basic move | Core | Jogs the robot in joints or in a Cartesian coordinate system, continuously or by increments. |
| [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB) | Basic move | Core | Stops the robot and clears all buffered motions. |
| [MC_MoveAxesAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB) | Basic move | Core | Moves the joints to an absolute joint position (point-to-point). |
| [MC_MoveDirectAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveDirectAbsoluteFB) | Basic move | Core | Moves joint-interpolated to an absolute Cartesian position (point-to-point). |
| [MC_MoveLinearAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveLinearAbsoluteFB) | Basic move | Core | Moves the tool on a straight line to an absolute Cartesian position. |
| [MC_ReturnToPrimaryFB](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB) | Basic move | Core | Brings the robot back to the path it left during an interruption, so that the motions can continue. |
| [MC_CalculateCartesianPositionFB](FunctionBlocks-Calculation-MC_CalculateCartesianPositionFB) | Calculation | Extended | Converts a Cartesian position from one frame into another without moving the robot. |
| [MC_CalculateForwardKinematicFB](FunctionBlocks-Calculation-MC_CalculateForwardKinematicFB) | Calculation | Extended | Calculates the Cartesian position that belongs to a joint position. |
| [MC_CalculateFrameFB](FunctionBlocks-Calculation-MC_CalculateFrameFB) | Calculation | Extended | Calculates a user frame from taught points. |
| [MC_CalculateInverseKinematicFB](FunctionBlocks-Calculation-MC_CalculateInverseKinematicFB) | Calculation | Extended | Calculates the joint position that belongs to a Cartesian position. |
| [MC_CalculateToolFB](FunctionBlocks-Calculation-MC_CalculateToolFB) | Calculation | Extended | Calculates the tool data (TCP) from poses taught at a fixed point. |
| [MC_LoadMeasurementAutomaticFB](FunctionBlocks-Calculation-MC_LoadMeasurementAutomaticFB) | Calculation | Optional | Lets the robot measure mass, centre of gravity and inertia of its load with a short measurement motion. |
| [MC_LoadMeasurementSequentialFB](FunctionBlocks-Calculation-MC_LoadMeasurementSequentialFB) | Calculation | Optional | Measures the load step by step in four poses chosen by the user. |
| [MC_ActivateConveyorTrackingFB](FunctionBlocks-ConveyorTracking-MC_ActivateConveyorTrackingFB) | Conveyor tracking | Optional | Switches conveyor tracking on while the block is enabled; the encoder is read by the robot controller or the PLC. |
| [MC_ConfigureConveyorFB](FunctionBlocks-ConveyorTracking-MC_ConfigureConveyorFB) | Conveyor tracking | Optional | Writes the configuration of a conveyor: origin, type and the zones in which the robot follows it. |
| [MC_RedefineTrackingPosFB](FunctionBlocks-ConveyorTracking-MC_RedefineTrackingPosFB) | Conveyor tracking | Optional | Tells the robot where a detected part lies on the conveyor and assigns it to a tracking frame. |
| [MC_SyncToConveyorFB](FunctionBlocks-ConveyorTracking-MC_SyncToConveyorFB) | Conveyor tracking | Optional | Synchronizes the robot with the part in a tracking frame, so that the following motions move with it. |
| [MC_ForceControlFB](FunctionBlocks-ForceControl-MC_ForceControlFB) | Force control | Optional | Controls a force or torque at the tool while the robot moves or stands, e.g. for pressing or grinding. |
| [MC_ForceLimitFB](FunctionBlocks-ForceControl-MC_ForceLimitFB) | Force control | Optional | Limits the force or torque the robot applies during its motions while the block is enabled. |
| [MC_ReadActualForceFB](FunctionBlocks-ForceControl-MC_ReadActualForceFB) | Force control | Optional | Reads the current force and torque at the tool. |
| [MC_CreateServerLogFB](FunctionBlocks-General-MC_CreateServerLogFB) | General | Core | Makes the robot controller store a snapshot of its event log, system states and command register as a server log and returns its ID. |
| [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB) | General | Core | Switches the drives of the robot on and keeps them on while the block is enabled. |
| [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB) | General | Core | Acknowledges the pending errors of the robot controller and of the library. |
| [MC_ReadServerLogFB](FunctionBlocks-General-MC_ReadServerLogFB) | General | Core | Reads a server log of the robot controller line by line into an array of text lines. |
| [MC_RestartControllerFB](FunctionBlocks-General-MC_RestartControllerFB) | General | Optional | Restarts the robot controller; the RobotTask connects again when it is back. |
| [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) | General | Core | Runs the interface: exchanges the telegrams with the robot controller, initializes and synchronizes the connection; called once per cycle. |
| [MC_SetOperationModeFB](FunctionBlocks-General-MC_SetOperationModeFB) | General | Optional | Switches the robot controller between the external operation modes (automatic, T1 and T2 external). |
| [MC_SetSequenceFB](FunctionBlocks-General-MC_SetSequenceFB) | General | Core | Selects the sequence (primary or secondary) to which the following commands are sent. |
| [MC_SwitchLanguageFB](FunctionBlocks-General-MC_SwitchLanguageFB) | General | Optional | Changes the language of the teach pendant. |
| [MC_UserLoginFB](FunctionBlocks-General-MC_UserLoginFB) | General | Optional | Logs a user in on the robot controller. |
| [MC_ReadActualPositionCyclicFB](FunctionBlocks-Read-MC_ReadActualPositionCyclicFB) | Read | Core | Provides the current position of the robot in every cycle from the cyclic data of the telegram. |
| [MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB) | Read | Core | Reads the current position once: Cartesian with configuration and turns, and the joint values. |
| [MC_ReadActualTCPVelocityFB](FunctionBlocks-Read-MC_ReadActualTCPVelocityFB) | Read | Optional | Reads the current speed of the tool center point. |
| [MC_ReadAnalogInputFB](FunctionBlocks-Read-MC_ReadAnalogInputFB) | Read | Optional | Reads an analog input of the robot controller. |
| [MC_ReadAnalogOutputFB](FunctionBlocks-Read-MC_ReadAnalogOutputFB) | Read | Optional | Reads the current value of an analog output of the robot controller. |
| [MC_ReadDHParameterFB](FunctionBlocks-Read-MC_ReadDHParameterFB) | Read | Optional | Reads the Denavit-Hartenberg parameters that describe the kinematics of the robot. |
| [MC_ReadDigitalInputsFB](FunctionBlocks-Read-MC_ReadDigitalInputsFB) | Read | Extended | Reads up to 40 digital inputs (5 bytes) of the robot controller, once or continuously. |
| [MC_ReadDigitalOutputsFB](FunctionBlocks-Read-MC_ReadDigitalOutputsFB) | Read | Extended | Reads up to 40 digital outputs (5 bytes) of the robot controller, once or continuously. |
| [MC_ReadFrameDataFB](FunctionBlocks-Read-MC_ReadFrameDataFB) | Read | Core | Reads a user frame stored on the robot controller. |
| [MC_ReadIntegersFB](FunctionBlocks-Read-MC_ReadIntegersFB) | Read | Extended | Reads integer registers of the robot controller. |
| [MC_ReadLoadDataFB](FunctionBlocks-Read-MC_ReadLoadDataFB) | Read | Core | Reads a load (payload) stored on the robot controller. |
| [MC_ReadMessagesFB](FunctionBlocks-Read-MC_ReadMessagesFB) | Read | Core | Fetches the pending messages of the robot controller into the message buffer of the library; used by the RobotTask. |
| [MC_ReadRealsFB](FunctionBlocks-Read-MC_ReadRealsFB) | Read | Extended | Reads real-number registers of the robot controller. |
| [MC_ReadRobotDataFB](FunctionBlocks-Read-MC_ReadRobotDataFB) | Read | Core | Reads the fixed data of the robot: vendor, controller, axes, cycle time and the supported functions; used by the RobotTask. |
| [MC_ReadRobotDefaultDynamicsFB](FunctionBlocks-Read-MC_ReadRobotDefaultDynamicsFB) | Read | Core | Reads the default speed, acceleration and jerk that motions use when no value is given. |
| [MC_ReadRobotReferenceDynamicsFB](FunctionBlocks-Read-MC_ReadRobotReferenceDynamicsFB) | Read | Core | Reads the reference dynamics, the 100 % values to which the percentages of the motion commands refer. |
| [MC_ReadRobotSWLimitsFB](FunctionBlocks-Read-MC_ReadRobotSWLimitsFB) | Read | Core | Reads the software limits of the joints. |
| [MC_ReadSystemVariableFB](FunctionBlocks-Read-MC_ReadSystemVariableFB) | Read | Extended | Reads up to 8 system parameters of the robot controller, e.g. serial number or firmware version. |
| [MC_ReadToolDataFB](FunctionBlocks-Read-MC_ReadToolDataFB) | Read | Core | Reads a tool stored on the robot controller. |
| [MC_SearchHardStopFB](FunctionBlocks-SearchHardstop-MC_SearchHardStopFB) | Search hard stop | Optional | Moves on a straight line until the robot touches an obstacle, e.g. to find the height of a surface. |
| [MC_SearchHardStopJFB](FunctionBlocks-SearchHardstop-MC_SearchHardStopJFB) | Search hard stop | Optional | Moves point-to-point to a joint position until the robot touches an obstacle. |
| [MC_CreateSplineFB](FunctionBlocks-Spline-MC_CreateSplineFB) | Spline | Optional | Creates a spline on the robot controller from points stored in the PLC. |
| [MC_DeleteSplineFB](FunctionBlocks-Spline-MC_DeleteSplineFB) | Spline | Optional | Deletes a spline from the robot controller. |
| [MC_DynamicSplineFB](FunctionBlocks-Spline-MC_DynamicSplineFB) | Spline | Optional | Creates a spline and moves along it at the same time, so that points can be sent while the robot is moving. |
| [MC_MoveSplineFB](FunctionBlocks-Spline-MC_MoveSplineFB) | Spline | Optional | Moves the robot along a spline created before. |
| [MC_MoveSuperImposedDynamicFB](FunctionBlocks-SuperImposing-MC_MoveSuperImposedDynamicFB) | Superimposing | Optional | Superimposes an offset on the running motion that follows every change while the block is enabled, e.g. for seam tracking. |
| [MC_MoveSuperImposedFB](FunctionBlocks-SuperImposing-MC_MoveSuperImposedFB) | Superimposing | Optional | Adds an offset to a running motion without interrupting it, e.g. a correction measured by a sensor. |
| [MC_ReactAtTriggerFB](FunctionBlocks-Trigger-MC_ReactAtTriggerFB) | Trigger | Extended | Lets the robot react by itself when a trigger fires: interrupt, stop, disable or abort. |
| [MC_SetTriggerErrorFB](FunctionBlocks-Trigger-MC_SetTriggerErrorFB) | Trigger | Extended | Fires a trigger when the robot reports an error or a message. |
| [MC_SetTriggerLimitFB](FunctionBlocks-Trigger-MC_SetTriggerLimitFB) | Trigger | Extended | Fires a trigger when a physical value exceeds a limit: joint current, force, following error or temperature. |
| [MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB) | Trigger | Optional | Fires a trigger at a point of a motion, defined by distance, speed or time. |
| [MC_SetTriggerRegisterFB](FunctionBlocks-Trigger-MC_SetTriggerRegisterFB) | Trigger | Extended | Fires a trigger when an input, output or register of the robot controller meets a condition. |
| [MC_SetTriggerUserFB](FunctionBlocks-Trigger-MC_SetTriggerUserFB) | Trigger | Extended | Fires a trigger on request of the PLC program. |
| [MC_WaitForTriggerFB](FunctionBlocks-Trigger-MC_WaitForTriggerFB) | Trigger | Extended | Holds the sequence of the robot until a trigger fires. |
| [MC_WaitTimeFB](FunctionBlocks-Trigger-MC_WaitTimeFB) | Trigger | Extended | Inserts a waiting time between two commands of a sequence. |
| [MC_ActivateWorkAreaFB](FunctionBlocks-WorkAreas-MC_ActivateWorkAreaFB) | Work areas | Optional | Activates or deactivates a work area and chooses how the robot reacts to it. |
| [MC_MonitorWorkAreaFB](FunctionBlocks-WorkAreas-MC_MonitorWorkAreaFB) | Work areas | Optional | Reports whether the robot is inside or outside the active work areas. |
| [MC_ReadWorkAreaFB](FunctionBlocks-WorkAreas-MC_ReadWorkAreaFB) | Work areas | Optional | Reads the definition of a work area. |
| [MC_WriteWorkAreaFB](FunctionBlocks-WorkAreas-MC_WriteWorkAreaFB) | Work areas | Optional | Defines a work area (box, cylinder, sphere or joint ranges) and the reaction of the robot to it. |
| [MC_WriteAnalogOutputFB](FunctionBlocks-Write-MC_WriteAnalogOutputFB) | Write | Optional | Writes an analog output of the robot controller. |
| [MC_WriteDigitalOutputsFB](FunctionBlocks-Write-MC_WriteDigitalOutputsFB) | Write | Extended | Writes a group of digital outputs of the robot controller. |
| [MC_WriteFrameDataFB](FunctionBlocks-Write-MC_WriteFrameDataFB) | Write | Core | Writes a user frame to the robot controller. |
| [MC_WriteIntegersFB](FunctionBlocks-Write-MC_WriteIntegersFB) | Write | Extended | Writes integer registers of the robot controller. |
| [MC_WriteLoadDataFB](FunctionBlocks-Write-MC_WriteLoadDataFB) | Write | Core | Writes a load (payload) to the robot controller. |
| [MC_WriteRealsFB](FunctionBlocks-Write-MC_WriteRealsFB) | Write | Extended | Writes real-number registers of the robot controller. |
| [MC_WriteRobotDefaultDynamicsFB](FunctionBlocks-Write-MC_WriteRobotDefaultDynamicsFB) | Write | Core | Changes the default speed, acceleration and jerk that motions use when no value is given. |
| [MC_WriteRobotReferenceDynamicsFB](FunctionBlocks-Write-MC_WriteRobotReferenceDynamicsFB) | Write | Core | Changes the reference dynamics, the 100 % values to which the percentages of the motion commands refer. |
| [MC_WriteRobotSWLimitsFB](FunctionBlocks-Write-MC_WriteRobotSWLimitsFB) | Write | Optional | Changes the software limits of the joints. |
| [MC_WriteSystemVariableFB](FunctionBlocks-Write-MC_WriteSystemVariableFB) | Write | Extended | Writes up to 8 system parameters of the robot controller. |
| [MC_WriteToolDataFB](FunctionBlocks-Write-MC_WriteToolDataFB) | Write | Core | Writes a tool to the robot controller. |
