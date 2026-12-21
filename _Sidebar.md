**[Home](Home)**

**Getting started**

- [Getting started: CODESYS](GettingStarted-CODESYS)
- [Getting started: C++](GettingStarted-Cpp)
- [Getting started: Python](GettingStarted-Python)
- [Getting started: TwinCAT](GettingStarted-TwinCAT)

**Guides**

- [Commissioning](Guide-Commissioning)
- [Error handling in the application](Guide-ErrorHandling)
- [Application example: pick and place](Guide-PickAndPlace)
- [Updating to a new version](Guide-Upgrading)

**Concepts**

- [Architecture](Concepts-Architecture)
- [Diagnostics](Concepts-Diagnostics)
- [Function block behavior](Concepts-FunctionBlockBehavior)
- [Motion parameters](Concepts-MotionParameters)
- [Operation modes](Concepts-OperationModes)
- [Positions and coordinate systems](Concepts-PositionsAndFrames)
- [Profiles](Concepts-Profiles)
- [RobotTask and initialization](Concepts-RobotTask)
- [Sequences](Concepts-Sequences)
- [States](Concepts-States)
- [Triggers](Concepts-Triggers)
- [User data](Concepts-UserData)

**[Function blocks](Reference-FunctionBlocks)**

<details><summary>General (10)</summary>

- [MC_CreateServerLogFB](FunctionBlocks-General-MC_CreateServerLogFB)
- [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB)
- [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB)
- [MC_ReadServerLogFB](FunctionBlocks-General-MC_ReadServerLogFB)
- [MC_RestartControllerFB](FunctionBlocks-General-MC_RestartControllerFB)
- [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB)
- [MC_SetOperationModeFB](FunctionBlocks-General-MC_SetOperationModeFB)
- [MC_SetSequenceFB](FunctionBlocks-General-MC_SetSequenceFB)
- [MC_SwitchLanguageFB](FunctionBlocks-General-MC_SwitchLanguageFB)
- [MC_UserLoginFB](FunctionBlocks-General-MC_UserLoginFB)

</details>

<details><summary>Basic move (9)</summary>

- [MC_ChangeSpeedOverrideFB](FunctionBlocks-BasicMove-MC_ChangeSpeedOverrideFB)
- [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB)
- [MC_GroupInterruptFB](FunctionBlocks-BasicMove-MC_GroupInterruptFB)
- [MC_GroupJogFB](FunctionBlocks-BasicMove-MC_GroupJogFB)
- [MC_GroupStopFB](FunctionBlocks-BasicMove-MC_GroupStopFB)
- [MC_MoveAxesAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveAxesAbsoluteFB)
- [MC_MoveDirectAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveDirectAbsoluteFB)
- [MC_MoveLinearAbsoluteFB](FunctionBlocks-BasicMove-MC_MoveLinearAbsoluteFB)
- [MC_ReturnToPrimaryFB](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB)

</details>

<details><summary>Advanced move (17)</summary>

- [MC_MoveApproachDirectFB](FunctionBlocks-AdvancedMove-MC_MoveApproachDirectFB)
- [MC_MoveApproachLinearFB](FunctionBlocks-AdvancedMove-MC_MoveApproachLinearFB)
- [MC_MoveAxesRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveAxesRelativeFB)
- [MC_MoveCircularAbsoluteFB](FunctionBlocks-AdvancedMove-MC_MoveCircularAbsoluteFB)
- [MC_MoveCircularCamFB](FunctionBlocks-AdvancedMove-MC_MoveCircularCamFB)
- [MC_MoveCircularRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveCircularRelativeFB)
- [MC_MoveDepartDirectFB](FunctionBlocks-AdvancedMove-MC_MoveDepartDirectFB)
- [MC_MoveDepartLinearFB](FunctionBlocks-AdvancedMove-MC_MoveDepartLinearFB)
- [MC_MoveDirectCamFB](FunctionBlocks-AdvancedMove-MC_MoveDirectCamFB)
- [MC_MoveDirectOffsetFB](FunctionBlocks-AdvancedMove-MC_MoveDirectOffsetFB)
- [MC_MoveDirectRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveDirectRelativeFB)
- [MC_MoveLinearAbsoluteJFB](FunctionBlocks-AdvancedMove-MC_MoveLinearAbsoluteJFB)
- [MC_MoveLinearCamFB](FunctionBlocks-AdvancedMove-MC_MoveLinearCamFB)
- [MC_MoveLinearOffsetFB](FunctionBlocks-AdvancedMove-MC_MoveLinearOffsetFB)
- [MC_MoveLinearRelativeFB](FunctionBlocks-AdvancedMove-MC_MoveLinearRelativeFB)
- [MC_MovePickPlaceDirectFB](FunctionBlocks-AdvancedMove-MC_MovePickPlaceDirectFB)
- [MC_MovePickPlaceLinearFB](FunctionBlocks-AdvancedMove-MC_MovePickPlaceLinearFB)

</details>

<details><summary>Read (19)</summary>

- [MC_ReadActualPositionCyclicFB](FunctionBlocks-Read-MC_ReadActualPositionCyclicFB)
- [MC_ReadActualPositionFB](FunctionBlocks-Read-MC_ReadActualPositionFB)
- [MC_ReadActualTCPVelocityFB](FunctionBlocks-Read-MC_ReadActualTCPVelocityFB)
- [MC_ReadAnalogInputFB](FunctionBlocks-Read-MC_ReadAnalogInputFB)
- [MC_ReadAnalogOutputFB](FunctionBlocks-Read-MC_ReadAnalogOutputFB)
- [MC_ReadDHParameterFB](FunctionBlocks-Read-MC_ReadDHParameterFB)
- [MC_ReadDigitalInputsFB](FunctionBlocks-Read-MC_ReadDigitalInputsFB)
- [MC_ReadDigitalOutputsFB](FunctionBlocks-Read-MC_ReadDigitalOutputsFB)
- [MC_ReadFrameDataFB](FunctionBlocks-Read-MC_ReadFrameDataFB)
- [MC_ReadIntegersFB](FunctionBlocks-Read-MC_ReadIntegersFB)
- [MC_ReadLoadDataFB](FunctionBlocks-Read-MC_ReadLoadDataFB)
- [MC_ReadMessagesFB](FunctionBlocks-Read-MC_ReadMessagesFB)
- [MC_ReadRealsFB](FunctionBlocks-Read-MC_ReadRealsFB)
- [MC_ReadRobotDataFB](FunctionBlocks-Read-MC_ReadRobotDataFB)
- [MC_ReadRobotDefaultDynamicsFB](FunctionBlocks-Read-MC_ReadRobotDefaultDynamicsFB)
- [MC_ReadRobotReferenceDynamicsFB](FunctionBlocks-Read-MC_ReadRobotReferenceDynamicsFB)
- [MC_ReadRobotSWLimitsFB](FunctionBlocks-Read-MC_ReadRobotSWLimitsFB)
- [MC_ReadSystemVariableFB](FunctionBlocks-Read-MC_ReadSystemVariableFB)
- [MC_ReadToolDataFB](FunctionBlocks-Read-MC_ReadToolDataFB)

</details>

<details><summary>Write (11)</summary>

- [MC_WriteAnalogOutputFB](FunctionBlocks-Write-MC_WriteAnalogOutputFB)
- [MC_WriteDigitalOutputsFB](FunctionBlocks-Write-MC_WriteDigitalOutputsFB)
- [MC_WriteFrameDataFB](FunctionBlocks-Write-MC_WriteFrameDataFB)
- [MC_WriteIntegersFB](FunctionBlocks-Write-MC_WriteIntegersFB)
- [MC_WriteLoadDataFB](FunctionBlocks-Write-MC_WriteLoadDataFB)
- [MC_WriteRealsFB](FunctionBlocks-Write-MC_WriteRealsFB)
- [MC_WriteRobotDefaultDynamicsFB](FunctionBlocks-Write-MC_WriteRobotDefaultDynamicsFB)
- [MC_WriteRobotReferenceDynamicsFB](FunctionBlocks-Write-MC_WriteRobotReferenceDynamicsFB)
- [MC_WriteRobotSWLimitsFB](FunctionBlocks-Write-MC_WriteRobotSWLimitsFB)
- [MC_WriteSystemVariableFB](FunctionBlocks-Write-MC_WriteSystemVariableFB)
- [MC_WriteToolDataFB](FunctionBlocks-Write-MC_WriteToolDataFB)

</details>

<details><summary>Trigger (8)</summary>

- [MC_ReactAtTriggerFB](FunctionBlocks-Trigger-MC_ReactAtTriggerFB)
- [MC_SetTriggerErrorFB](FunctionBlocks-Trigger-MC_SetTriggerErrorFB)
- [MC_SetTriggerLimitFB](FunctionBlocks-Trigger-MC_SetTriggerLimitFB)
- [MC_SetTriggerMotionFB](FunctionBlocks-Trigger-MC_SetTriggerMotionFB)
- [MC_SetTriggerRegisterFB](FunctionBlocks-Trigger-MC_SetTriggerRegisterFB)
- [MC_SetTriggerUserFB](FunctionBlocks-Trigger-MC_SetTriggerUserFB)
- [MC_WaitForTriggerFB](FunctionBlocks-Trigger-MC_WaitForTriggerFB)
- [MC_WaitTimeFB](FunctionBlocks-Trigger-MC_WaitTimeFB)

</details>

<details><summary>Calculation (7)</summary>

- [MC_CalculateCartesianPositionFB](FunctionBlocks-Calculation-MC_CalculateCartesianPositionFB)
- [MC_CalculateForwardKinematicFB](FunctionBlocks-Calculation-MC_CalculateForwardKinematicFB)
- [MC_CalculateFrameFB](FunctionBlocks-Calculation-MC_CalculateFrameFB)
- [MC_CalculateInverseKinematicFB](FunctionBlocks-Calculation-MC_CalculateInverseKinematicFB)
- [MC_CalculateToolFB](FunctionBlocks-Calculation-MC_CalculateToolFB)
- [MC_LoadMeasurementAutomaticFB](FunctionBlocks-Calculation-MC_LoadMeasurementAutomaticFB)
- [MC_LoadMeasurementSequentialFB](FunctionBlocks-Calculation-MC_LoadMeasurementSequentialFB)

</details>

<details><summary>Additional (19)</summary>

- [MC_AbortMeasuringInputFB](FunctionBlocks-Additional-MC_AbortMeasuringInputFB)
- [MC_ActivateNextCommandFB](FunctionBlocks-Additional-MC_ActivateNextCommandFB)
- [MC_AvoidSingularityFB](FunctionBlocks-Additional-MC_AvoidSingularityFB)
- [MC_BrakeTestFB](FunctionBlocks-Additional-MC_BrakeTestFB)
- [MC_CallSubprogramFB](FunctionBlocks-Additional-MC_CallSubprogramFB)
- [MC_CollisionDetectionFB](FunctionBlocks-Additional-MC_CollisionDetectionFB)
- [MC_ExchangeConfigurationFB](FunctionBlocks-Additional-MC_ExchangeConfigurationFB)
- [MC_FreeDriveFB](FunctionBlocks-Additional-MC_FreeDriveFB)
- [MC_MeasuringInputFB](FunctionBlocks-Additional-MC_MeasuringInputFB)
- [MC_OpenBrakeFB](FunctionBlocks-Additional-MC_OpenBrakeFB)
- [MC_PathAccuracyModeFB](FunctionBlocks-Additional-MC_PathAccuracyModeFB)
- [MC_ReadCallSubprogramCyclicFB](FunctionBlocks-Additional-MC_ReadCallSubprogramCyclicFB)
- [MC_ReadSafeReferencePositionFB](FunctionBlocks-Additional-MC_ReadSafeReferencePositionFB)
- [MC_SafeReferencingFB](FunctionBlocks-Additional-MC_SafeReferencingFB)
- [MC_ShiftPositionFB](FunctionBlocks-Additional-MC_ShiftPositionFB)
- [MC_SoftSwitchTcpFB](FunctionBlocks-Additional-MC_SoftSwitchTcpFB)
- [MC_StopSubprogramFB](FunctionBlocks-Additional-MC_StopSubprogramFB)
- [MC_UnitMeasurementFB](FunctionBlocks-Additional-MC_UnitMeasurementFB)
- [MC_WriteCallSubprogramCyclicFB](FunctionBlocks-Additional-MC_WriteCallSubprogramCyclicFB)

</details>

<details><summary>Work areas (4)</summary>

- [MC_ActivateWorkAreaFB](FunctionBlocks-WorkAreas-MC_ActivateWorkAreaFB)
- [MC_MonitorWorkAreaFB](FunctionBlocks-WorkAreas-MC_MonitorWorkAreaFB)
- [MC_ReadWorkAreaFB](FunctionBlocks-WorkAreas-MC_ReadWorkAreaFB)
- [MC_WriteWorkAreaFB](FunctionBlocks-WorkAreas-MC_WriteWorkAreaFB)

</details>

<details><summary>Spline (4)</summary>

- [MC_CreateSplineFB](FunctionBlocks-Spline-MC_CreateSplineFB)
- [MC_DeleteSplineFB](FunctionBlocks-Spline-MC_DeleteSplineFB)
- [MC_DynamicSplineFB](FunctionBlocks-Spline-MC_DynamicSplineFB)
- [MC_MoveSplineFB](FunctionBlocks-Spline-MC_MoveSplineFB)

</details>

<details><summary>Superimposing (2)</summary>

- [MC_MoveSuperImposedDynamicFB](FunctionBlocks-SuperImposing-MC_MoveSuperImposedDynamicFB)
- [MC_MoveSuperImposedFB](FunctionBlocks-SuperImposing-MC_MoveSuperImposedFB)

</details>

<details><summary>Search hard stop (2)</summary>

- [MC_SearchHardStopFB](FunctionBlocks-SearchHardstop-MC_SearchHardStopFB)
- [MC_SearchHardStopJFB](FunctionBlocks-SearchHardstop-MC_SearchHardStopJFB)

</details>

<details><summary>Conveyor tracking (4)</summary>

- [MC_ActivateConveyorTrackingFB](FunctionBlocks-ConveyorTracking-MC_ActivateConveyorTrackingFB)
- [MC_ConfigureConveyorFB](FunctionBlocks-ConveyorTracking-MC_ConfigureConveyorFB)
- [MC_RedefineTrackingPosFB](FunctionBlocks-ConveyorTracking-MC_RedefineTrackingPosFB)
- [MC_SyncToConveyorFB](FunctionBlocks-ConveyorTracking-MC_SyncToConveyorFB)

</details>

<details><summary>Force control (3)</summary>

- [MC_ForceControlFB](FunctionBlocks-ForceControl-MC_ForceControlFB)
- [MC_ForceLimitFB](FunctionBlocks-ForceControl-MC_ForceLimitFB)
- [MC_ReadActualForceFB](FunctionBlocks-ForceControl-MC_ReadActualForceFB)

</details>

**[Structures](Reference-Structures)**

<details><summary>Cartesian positions and forces (7)</summary>

- [RobotCartesianForce](Structures-RobotCartesianForce)
- [RobotCartesianForceExt](Structures-RobotCartesianForceExt)
- [RobotCartesianForceShort](Structures-RobotCartesianForceShort)
- [RobotCartesianPosition](Structures-RobotCartesianPosition)
- [RobotCartesianPositionBase](Structures-RobotCartesianPositionBase)
- [RobotCartesianPositionExt](Structures-RobotCartesianPositionExt)
- [RobotCartesianPositionShort](Structures-RobotCartesianPositionShort)

</details>

<details><summary>Joint positions and currents (6)</summary>

- [RobotJointCurrent](Structures-RobotJointCurrent)
- [RobotJointCurrentExt](Structures-RobotJointCurrentExt)
- [RobotJointCurrentShort](Structures-RobotJointCurrentShort)
- [RobotJointPosition](Structures-RobotJointPosition)
- [RobotJointPositionExt](Structures-RobotJointPositionExt)
- [RobotJointPositionShort](Structures-RobotJointPositionShort)

</details>

<details><summary>Axes (4)</summary>

- [AxisExternalUnit](Structures-AxisExternalUnit)
- [AxisExternalUsed](Structures-AxisExternalUsed)
- [AxisJointUnit](Structures-AxisJointUnit)
- [AxisJointUsed](Structures-AxisJointUsed)

</details>

<details><summary>Dynamics (3)</summary>

- [DefaultDynamics](Structures-DefaultDynamics)
- [ReferenceDynamics](Structures-ReferenceDynamics)
- [RobotDynamics](Structures-RobotDynamics)

</details>

<details><summary>Tool, frame, load and other data (14)</summary>

- [CyclicStateData](Structures-CyclicStateData)
- [Frame](Structures-Frame)
- [FrameData](Structures-FrameData)
- [Load](Structures-Load)
- [LoadData](Structures-LoadData)
- [RobotSubProgramData](Structures-RobotSubProgramData)
- [RobotWorkArea](Structures-RobotWorkArea)
- [RobotWorkAreaData](Structures-RobotWorkAreaData)
- [RobotWorkAreaDataLimitCartesian](Structures-RobotWorkAreaDataLimitCartesian)
- [RobotWorkAreaDataLimitJoint](Structures-RobotWorkAreaDataLimitJoint)
- [SplineData](Structures-SplineData)
- [Tool](Structures-Tool)
- [ToolData](Structures-ToolData)
- [UserData](Structures-UserData)

</details>

<details><summary>Common (4)</summary>

- [CmdHeader](Structures-CmdHeader)
- [LogParameter](Structures-LogParameter)
- [RobotCoordinateSystemParameters](Structures-RobotCoordinateSystemParameters)
- [RspHeader](Structures-RspHeader)

</details>

<details><summary>Date and time (4)</summary>

- [IEC_DATE](Structures-IEC_DATE)
- [IEC_TIME](Structures-IEC_TIME)
- [IEC_TIMESTAMP](Structures-IEC_TIMESTAMP)
- [SystemTime](Structures-SystemTime)

</details>

<details><summary>Miscellaneous (23)</summary>

- [AlarmMessage](Structures-AlarmMessage)
- [ArmConfigParameter](Structures-ArmConfigParameter)
- [AuxOffset](Structures-AuxOffset)
- [CoordinateSystem](Structures-CoordinateSystem)
- [DataEnableSync](Structures-DataEnableSync)
- [DataInSync](Structures-DataInSync)
- [DHParameter](Structures-DHParameter)
- [ExecutionModeAllowed](Structures-ExecutionModeAllowed)
- [ExternalAxesFlags](Structures-ExternalAxesFlags)
- [ForceStatus](Structures-ForceStatus)
- [FragmentAction](Structures-FragmentAction)
- [JogControl](Structures-JogControl)
- [MeasuringInputResult](Structures-MeasuringInputResult)
- [ProcessingModeAllowed](Structures-ProcessingModeAllowed)
- [RaStatusWord](Structures-RaStatusWord)
- [RCSupportedFunctions](Structures-RCSupportedFunctions)
- [RobotAxesFlags](Structures-RobotAxesFlags)
- [SWLimits](Structures-SWLimits)
- [SynchronizationModes](Structures-SynchronizationModes)
- [SyncUserInteraction](Structures-SyncUserInteraction)
- [TrackingStatus](Structures-TrackingStatus)
- [TurnNumber](Structures-TurnNumber)
- [VersionStruct](Structures-VersionStruct)

</details>

<details><summary>Axes group (internal) (39)</summary>

- [AxesGroup](Structures-AxesGroup)
- [AxesGroupAcyclic](Structures-AxesGroupAcyclic)
- [AxesGroupAcyclicAcrEntry](Structures-AxesGroupAcyclicAcrEntry)
- [AxesGroupAcyclicAcrEntryCmdBuffer](Structures-AxesGroupAcyclicAcrEntryCmdBuffer)
- [AxesGroupAcyclicAcrEntryRspBuffer](Structures-AxesGroupAcyclicAcrEntryRspBuffer)
- [AxesGroupAcyclicExecutionOrderList](Structures-AxesGroupAcyclicExecutionOrderList)
- [AxesGroupCyclic](Structures-AxesGroupCyclic)
- [AxesGroupCyclicOptionalData](Structures-AxesGroupCyclicOptionalData)
- [AxesGroupCyclicOptionalDataCartesianPosition](Structures-AxesGroupCyclicOptionalDataCartesianPosition)
- [AxesGroupCyclicOptionalDataCartesianPositionExt](Structures-AxesGroupCyclicOptionalDataCartesianPositionExt)
- [AxesGroupCyclicOptionalDataCurrent](Structures-AxesGroupCyclicOptionalDataCurrent)
- [AxesGroupCyclicOptionalDataCurrentExt](Structures-AxesGroupCyclicOptionalDataCurrentExt)
- [AxesGroupCyclicOptionalDataForce](Structures-AxesGroupCyclicOptionalDataForce)
- [AxesGroupCyclicOptionalDataForceExt](Structures-AxesGroupCyclicOptionalDataForceExt)
- [AxesGroupCyclicOptionalDataJointPosition](Structures-AxesGroupCyclicOptionalDataJointPosition)
- [AxesGroupCyclicOptionalDataJointPositionExt](Structures-AxesGroupCyclicOptionalDataJointPositionExt)
- [AxesGroupCyclicOptionalDataPlcToRob](Structures-AxesGroupCyclicOptionalDataPlcToRob)
- [AxesGroupCyclicOptionalDataRobToPlc](Structures-AxesGroupCyclicOptionalDataRobToPlc)
- [AxesGroupCyclicOptionalDataSubProgram](Structures-AxesGroupCyclicOptionalDataSubProgram)
- [AxesGroupCyclicPlcToRob](Structures-AxesGroupCyclicPlcToRob)
- [AxesGroupCyclicRobToPlc](Structures-AxesGroupCyclicRobToPlc)
- [AxesGroupMessageLog](Structures-AxesGroupMessageLog)
- [AxesGroupParameter](Structures-AxesGroupParameter)
- [AxesGroupParameterOptionalCyclic](Structures-AxesGroupParameterOptionalCyclic)
- [AxesGroupParameterOptionalCyclicPlcToRob](Structures-AxesGroupParameterOptionalCyclicPlcToRob)
- [AxesGroupParameterOptionalCyclicRobToPlc](Structures-AxesGroupParameterOptionalCyclicRobToPlc)
- [AxesGroupParameterPlc](Structures-AxesGroupParameterPlc)
- [AxesGroupParameterPlcOptionalCyclic](Structures-AxesGroupParameterPlcOptionalCyclic)
- [AxesGroupParameterPlcParameter](Structures-AxesGroupParameterPlcParameter)
- [AxesGroupParameterRob](Structures-AxesGroupParameterRob)
- [AxesGroupParameterRobOptionalCyclic](Structures-AxesGroupParameterRobOptionalCyclic)
- [AxesGroupParameterRobParameter](Structures-AxesGroupParameterRobParameter)
- [AxesGroupState](Structures-AxesGroupState)
- [AxesGroupStateDataChanged](Structures-AxesGroupStateDataChanged)
- [AxesGroupStateSynchronizing](Structures-AxesGroupStateSynchronizing)
- [AxesGroupStateSyncState](Structures-AxesGroupStateSyncState)
- [AxesGroupStateSyncStateNo](Structures-AxesGroupStateSyncStateNo)
- [AxesGroupStateSyncStatePlc](Structures-AxesGroupStateSyncStatePlc)
- [AxesGroupStateSyncStateRob](Structures-AxesGroupStateSyncStateRob)

</details>

<details><summary>Telegram (internal) (40)</summary>

- [Telegram](Structures-Telegram)
- [TelegramPlcToRob](Structures-TelegramPlcToRob)
- [TelegramPlcToRobCommand](Structures-TelegramPlcToRobCommand)
- [TelegramPlcToRobCommandHeader](Structures-TelegramPlcToRobCommandHeader)
- [TelegramPlcToRobCyclicData](Structures-TelegramPlcToRobCyclicData)
- [TelegramPlcToRobCyclicOptionalCartesianPosition](Structures-TelegramPlcToRobCyclicOptionalCartesianPosition)
- [TelegramPlcToRobCyclicOptionalCartesianPositionExt](Structures-TelegramPlcToRobCyclicOptionalCartesianPositionExt)
- [TelegramPlcToRobCyclicOptionalCurrent](Structures-TelegramPlcToRobCyclicOptionalCurrent)
- [TelegramPlcToRobCyclicOptionalCurrentExt](Structures-TelegramPlcToRobCyclicOptionalCurrentExt)
- [TelegramPlcToRobCyclicOptionalData](Structures-TelegramPlcToRobCyclicOptionalData)
- [TelegramPlcToRobCyclicOptionalForce](Structures-TelegramPlcToRobCyclicOptionalForce)
- [TelegramPlcToRobCyclicOptionalForceExt](Structures-TelegramPlcToRobCyclicOptionalForceExt)
- [TelegramPlcToRobCyclicOptionalJointPosition](Structures-TelegramPlcToRobCyclicOptionalJointPosition)
- [TelegramPlcToRobCyclicOptionalJointPositionExt](Structures-TelegramPlcToRobCyclicOptionalJointPositionExt)
- [TelegramPlcToRobCyclicOptionalSubProgramData](Structures-TelegramPlcToRobCyclicOptionalSubProgramData)
- [TelegramPlcToRobFooter](Structures-TelegramPlcToRobFooter)
- [TelegramPlcToRobFragment](Structures-TelegramPlcToRobFragment)
- [TelegramPlcToRobFragmentHeader](Structures-TelegramPlcToRobFragmentHeader)
- [TelegramPlcToRobHeader](Structures-TelegramPlcToRobHeader)
- [TelegramPlcToRobSequence](Structures-TelegramPlcToRobSequence)
- [TelegramPlcToRobSequenceHeader](Structures-TelegramPlcToRobSequenceHeader)
- [TelegramRobToPlc](Structures-TelegramRobToPlc)
- [TelegramRobToPlcCommand](Structures-TelegramRobToPlcCommand)
- [TelegramRobToPlcCommandHeader](Structures-TelegramRobToPlcCommandHeader)
- [TelegramRobToPlcCyclicOptionalCartesianPosition](Structures-TelegramRobToPlcCyclicOptionalCartesianPosition)
- [TelegramRobToPlcCyclicOptionalCartesianPositionExt](Structures-TelegramRobToPlcCyclicOptionalCartesianPositionExt)
- [TelegramRobToPlcCyclicOptionalCurrent](Structures-TelegramRobToPlcCyclicOptionalCurrent)
- [TelegramRobToPlcCyclicOptionalCurrentExt](Structures-TelegramRobToPlcCyclicOptionalCurrentExt)
- [TelegramRobToPlcCyclicOptionalData](Structures-TelegramRobToPlcCyclicOptionalData)
- [TelegramRobToPlcCyclicOptionalForce](Structures-TelegramRobToPlcCyclicOptionalForce)
- [TelegramRobToPlcCyclicOptionalForceExt](Structures-TelegramRobToPlcCyclicOptionalForceExt)
- [TelegramRobToPlcCyclicOptionalJointPosition](Structures-TelegramRobToPlcCyclicOptionalJointPosition)
- [TelegramRobToPlcCyclicOptionalJointPositionExt](Structures-TelegramRobToPlcCyclicOptionalJointPositionExt)
- [TelegramRobToPlcCyclicOptionalSubProgramData](Structures-TelegramRobToPlcCyclicOptionalSubProgramData)
- [TelegramRobToPlcFooter](Structures-TelegramRobToPlcFooter)
- [TelegramRobToPlcFragment](Structures-TelegramRobToPlcFragment)
- [TelegramRobToPlcFragmentHeader](Structures-TelegramRobToPlcFragmentHeader)
- [TelegramRobToPlcHeader](Structures-TelegramRobToPlcHeader)
- [TelegramRobToPlcSequence](Structures-TelegramRobToPlcSequence)
- [TelegramRobToPlcSequenceHeader](Structures-TelegramRobToPlcSequenceHeader)

</details>

**[Enumerations](Reference-Enumerations)**

<details><summary>Modes (44)</summary>

- [AbortingMode](Enumerations-AbortingMode)
- [AbortingModeEnum](Enumerations-AbortingModeEnum)
- [BlendingMode](Enumerations-BlendingMode)
- [CircMode](Enumerations-CircMode)
- [CollisionReactionMode](Enumerations-CollisionReactionMode)
- [ConnectionMode](Enumerations-ConnectionMode)
- [DefinitionMode](Enumerations-DefinitionMode)
- [DetectionMode](Enumerations-DetectionMode)
- [ErrorTriggerMode](Enumerations-ErrorTriggerMode)
- [ExecutionMode](Enumerations-ExecutionMode)
- [FrameCalculationMode](Enumerations-FrameCalculationMode)
- [FunctionMode](Enumerations-FunctionMode)
- [InterpolationMode](Enumerations-InterpolationMode)
- [JogMode](Enumerations-JogMode)
- [LimitMode](Enumerations-LimitMode)
- [LoadMeasurementMode](Enumerations-LoadMeasurementMode)
- [LogonMode](Enumerations-LogonMode)
- [MeasuringIoMode](Enumerations-MeasuringIoMode)
- [MeasuringUnitMode](Enumerations-MeasuringUnitMode)
- [OperationMode](Enumerations-OperationMode)
- [OrientationMode](Enumerations-OrientationMode)
- [OriMode](Enumerations-OriMode)
- [ProcessingMode](Enumerations-ProcessingMode)
- [ProcessingModeEnum](Enumerations-ProcessingModeEnum)
- [ResistanceForceMode](Enumerations-ResistanceForceMode)
- [ReturnMode](Enumerations-ReturnMode)
- [SensorConnectionMode](Enumerations-SensorConnectionMode)
- [SingularityAvoidanceMode](Enumerations-SingularityAvoidanceMode)
- [SplineMode](Enumerations-SplineMode)
- [StepMode](Enumerations-StepMode)
- [StopMode](Enumerations-StopMode)
- [SyncInMode](Enumerations-SyncInMode)
- [SyncMode](Enumerations-SyncMode)
- [ThresholdMode](Enumerations-ThresholdMode)
- [ToolCalculationMode](Enumerations-ToolCalculationMode)
- [TrajectoryMode](Enumerations-TrajectoryMode)
- [TransformMode](Enumerations-TransformMode)
- [TriggerModeIo](Enumerations-TriggerModeIo)
- [TriggerModeLimit](Enumerations-TriggerModeLimit)
- [TriggerModeMeasurement](Enumerations-TriggerModeMeasurement)
- [TriggerReactionMode](Enumerations-TriggerReactionMode)
- [TurnMode](Enumerations-TurnMode)
- [TurnModeEnum](Enumerations-TurnModeEnum)
- [WorkAreaReactionMode](Enumerations-WorkAreaReactionMode)

</details>

<details><summary>States (9)</summary>

- [ActiveCommandRegisterState](Enumerations-ActiveCommandRegisterState)
- [BufferStateCmd](Enumerations-BufferStateCmd)
- [BufferStateRsp](Enumerations-BufferStateRsp)
- [CmdMessageState](Enumerations-CmdMessageState)
- [InitializationState](Enumerations-InitializationState)
- [RaPowerState](Enumerations-RaPowerState)
- [RaSequenceState](Enumerations-RaSequenceState)
- [RiState](Enumerations-RiState)
- [TelegramState](Enumerations-TelegramState)

</details>

<details><summary>Types (9)</summary>

- [AreaType](Enumerations-AreaType)
- [AreaTypeEnum](Enumerations-AreaTypeEnum)
- [AxesGroupParameterCmdEntries](Enumerations-AxesGroupParameterCmdEntries)
- [CmdType](Enumerations-CmdType)
- [ConveyorType](Enumerations-ConveyorType)
- [DataType](Enumerations-DataType)
- [MessageType](Enumerations-MessageType)
- [ReferenceType](Enumerations-ReferenceType)
- [UnitType](Enumerations-UnitType)

</details>

<details><summary>Sequence flag (2)</summary>

- [SequenceFlag](Enumerations-SequenceFlag)
- [SequenceFlagEnum](Enumerations-SequenceFlagEnum)

</details>

<details><summary>Levels (5)</summary>

- [LogLevel](Enumerations-LogLevel)
- [LogLevelEnum](Enumerations-LogLevelEnum)
- [MessageLevel](Enumerations-MessageLevel)
- [MessageLevelEnum](Enumerations-MessageLevelEnum)
- [PriorityLevel](Enumerations-PriorityLevel)

</details>

<details><summary>Arm configuration (3)</summary>

- [ArmConfigElbow](Enumerations-ArmConfigElbow)
- [ArmConfigShoulder](Enumerations-ArmConfigShoulder)
- [ArmConfigWrist](Enumerations-ArmConfigWrist)

</details>

<details><summary>Error, warning and info IDs (3)</summary>

- [RobotLibraryErrorIdEnum](Enumerations-RobotLibraryErrorIdEnum)
- [RobotLibraryInfoIdEnum](Enumerations-RobotLibraryInfoIdEnum)
- [RobotLibraryWarningIdEnum](Enumerations-RobotLibraryWarningIdEnum)

</details>

<details><summary>Miscellaneous (14)</summary>

- [AxisUnit](Enumerations-AxisUnit)
- [CircPlane](Enumerations-CircPlane)
- [ComDirection](Enumerations-ComDirection)
- [ControlHalfByte](Enumerations-ControlHalfByte)
- [ErrorReaction](Enumerations-ErrorReaction)
- [LoadMeasurementSteps](Enumerations-LoadMeasurementSteps)
- [PathChoice](Enumerations-PathChoice)
- [ReferenceElement](Enumerations-ReferenceElement)
- [Severity](Enumerations-Severity)
- [SyncDirection](Enumerations-SyncDirection)
- [SyncReaction](Enumerations-SyncReaction)
- [SyncTime](Enumerations-SyncTime)
- [TriggerCondition](Enumerations-TriggerCondition)
- [UnitLimitAxis](Enumerations-UnitLimitAxis)

</details>

**Reference**

- [Elementary data types](Reference-ElementaryDataTypes)
- [Constants and library parameters](Reference-Constants)
- [Functions](Reference-Functions)
- [Error IDs](Reference-ErrorIDs)
- [Versions and compatibility](Reference-Versions)

**Python**

- [Python API](Python-API)

**C++**

- [C++ API](Cpp-API)

**Teach pendant (HMI)**

- [Teach pendant (SRCI_CLIENT_PY_HMI)](HMI-Introduction)
- [Teach pendant: operating manual](HMI-OperatingManual)

**TCP/IP bridge**

- [TCP/IP bridge (SRCI_SERVER_BRIDGE_TCP_IP)](Bridge-TcpIp)

**Help**

- [Troubleshooting](Troubleshooting)
- [FAQ](FAQ)
- [Glossary](Glossary)

**Robot vendors**

- [Overview](Introduction-RobotVendors)

<details><summary>Vendor pages</summary>

- [ABB](RobotSpecificInformation-ABB)
- [Comau](RobotSpecificInformation-Comau)
- [Duco](RobotSpecificInformation-Duco)
- [Epson](RobotSpecificInformation-Epson)
- [Fairino](RobotSpecificInformation-Fairino)
- [Fanuc](RobotSpecificInformation-Fanuc)
- [Huayan Robotics (Han's)](RobotSpecificInformation-HuayanRobots)
- [JAKA](RobotSpecificInformation-Jaka)
- [Kawasaki Robotics](RobotSpecificInformation-Kawasaki)
- [KUKA](RobotSpecificInformation-Kuka)
- [Mitsubishi Electric](RobotSpecificInformation-Mitsubishi)
- [Stäubli](RobotSpecificInformation-Staubli)
- [TM Robot](RobotSpecificInformation-TechmanRobot)
- [Universal Robots](RobotSpecificInformation-UniversalRobots)
- [Yaskawa](RobotSpecificInformation-Yaskawa)
- [iNextBot](RobotSpecificInformation-iNextBot)

</details>
