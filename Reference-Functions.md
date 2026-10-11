# Functions

Besides the function blocks, the library contains functions. Most of them are used inside the
library – to pack and unpack the telegram, to convert values and to write readable log entries –
but you can call them in your own program as well, for example to show an enumeration value as
text in a visualization.

- **Structured Text:** call them by name, e.g. `sText := BLENDING_MODE_TO_STRING(Value := MyMode);`.
- **Python:** the functions have the same names and live in the package `srci.functions`, sorted
  into the same folders. They are called with keyword arguments:

```python
from srci.functions.Convert.TO_STRING.ABORTING_MODE_TO_STRING import ABORTING_MODE_TO_STRING
from srci.types import AbortingMode

ABORTING_MODE_TO_STRING(Value=AbortingMode.BUFFER)   # 'BUFFER (0)'
```

## Check

<a id="check"></a>

Compare two data sets, e.g. the tool data in the PLC with the data read from the robot.

| Function<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|
| `IsDefaultDynamicsEqual(Data1: DefaultDynamics, Data2: DefaultDynamics, IgnoreTimestamp: BOOL)`<br>→ [BOOL](Reference-ElementaryDataTypes) | TRUE if both [DefaultDynamics](Structures-DefaultDynamics) values are equal; with `IgnoreTimestamp` the time stamps are not compared. |
| `IsFrameDataEqual(Data1: FrameData, Data2: FrameData, IgnoreTimestamp: BOOL)`<br>→ [BOOL](Reference-ElementaryDataTypes) | TRUE if both [FrameData](Structures-FrameData) values are equal; with `IgnoreTimestamp` the time stamps are not compared. |
| `IsLoadDataEqual(Data1: LoadData, Data2: LoadData, IgnoreTimestamp: BOOL)`<br>→ [BOOL](Reference-ElementaryDataTypes) | TRUE if both [LoadData](Structures-LoadData) values are equal; with `IgnoreTimestamp` the time stamps are not compared. |
| `IsReferenceDynamicsEqual(Data1: ReferenceDynamics, Data2: ReferenceDynamics, IgnoreTimestamp: BOOL)`<br>→ [BOOL](Reference-ElementaryDataTypes) | TRUE if both [ReferenceDynamics](Structures-ReferenceDynamics) values are equal; with `IgnoreTimestamp` the time stamps are not compared. |
| `IsSwLimitsEqual(Data1: SWLimits, Data2: SWLimits, IgnoreTimestamp: BOOL)`<br>→ [BOOL](Reference-ElementaryDataTypes) | TRUE if both [SWLimits](Structures-SWLimits) values are equal; with `IgnoreTimestamp` the time stamps are not compared. |
| `IsToolDataEqual(Data1: ToolData, Data2: ToolData, IgnoreTimestamp: BOOL)`<br>→ [BOOL](Reference-ElementaryDataTypes) | TRUE if both [ToolData](Structures-ToolData) values are equal; with `IgnoreTimestamp` the time stamps are not compared. |
| `IsWorkAreaEqual(Data1: RobotWorkAreaData, Data2: RobotWorkAreaData, IgnoreTimestamp: BOOL)`<br>→ [BOOL](Reference-ElementaryDataTypes) | TRUE if both [RobotWorkAreaData](Structures-RobotWorkAreaData) values are equal; with `IgnoreTimestamp` the time stamps are not compared. |

## Common

<a id="common"></a>

Timer helpers used by the step chains of the blocks.

| Function<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|
| `CheckTimeout(rTimer: REFERENCE TO TON)`<br>→ [DINT](Reference-ElementaryDataTypes) | Calls the given timer and returns OK when its time is over, otherwise RUNNING. |
| `SetTimeout(PT: TIME, rTimer: REFERENCE TO TON)`<br>→ [DINT](Reference-ElementaryDataTypes) | Restarts the given timer with the time PT and returns OK. |

## Convert

<a id="convert"></a>

Conversions between the data types of the library and the format of the telegram, and texts of
enumeration values (`<ENUMERATION>_TO_STRING`, result like `BUFFER (0)`).

| Function<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|
| `ABORTING_MODE_TO_STRING(Value: AbortingMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [AbortingMode](Enumerations-AbortingMode) as text, e.g. `NAME (0)`. |
| `ALARM_MESSAGE_TO_STRING(Message: AlarmMessage)`<br>→ [STRING(MESSAGE_TEXT_LEN)](Reference-ElementaryDataTypes) | A message of the message buffer as one line of text. |
| `AREA_TYPE_TO_STRING(Value: AreaType)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [AreaType](Enumerations-AreaType) as text, e.g. `NAME (0)`. |
| `ARM_CONFIG_ELBOW_TO_STRING(Value: ArmConfigElbow)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ArmConfigElbow](Enumerations-ArmConfigElbow) as text, e.g. `NAME (0)`. |
| `ARM_CONFIG_SHOULDER_TO_STRING(Value: ArmConfigShoulder)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ArmConfigShoulder](Enumerations-ArmConfigShoulder) as text, e.g. `NAME (0)`. |
| `ARM_CONFIG_TO_STRING(Value: ArmConfigParameter)`<br>→ [STRING](Reference-ElementaryDataTypes) | A robot configuration (shoulder, elbow, wrist) as readable text. |
| `ARM_CONFIG_WRIST_TO_STRING(Value: ArmConfigWrist)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ArmConfigWrist](Enumerations-ArmConfigWrist) as text, e.g. `NAME (0)`. |
| `ArmConfigParameterToBytes(Value: ArmConfigParameter)`<br>→ ARRAY[0..1] OF<br>[BYTE](Reference-ElementaryDataTypes) | Packs a robot configuration (shoulder, elbow, wrist) into the two bytes of the telegram. |
| `BLENDING_MODE_TO_STRING(Value: BlendingMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [BlendingMode](Enumerations-BlendingMode) as text, e.g. `NAME (0)`. |
| `BYTE_TO_STRING_BIN(Value: BYTE)`<br>→ [STRING](Reference-ElementaryDataTypes) | A byte as text of eight binary digits. |
| `BytesToRCSupportedFunctions(Bytes: ARRAY[0..18] OF BYTE)`<br>→ [RCSupportedFunctions](Structures-RCSupportedFunctions) | Unpacks the bit list of the functions supported by the robot controller. |
| `ByteToAxisExternalUnit(AxisExternalUnit: BYTE)`<br>→ [AxisExternalUnit](Structures-AxisExternalUnit) | Unpacks the unit bits of the external axes (linear or rotary) from a byte of the telegram. |
| `ByteToAxisExternalUsed(AxisExternalUsed: BYTE)`<br>→ [AxisExternalUsed](Structures-AxisExternalUsed) | Unpacks the flags of the used external axes from a byte of the telegram. |
| `ByteToAxisJointUnit(AxisJointUnit: BYTE)`<br>→ [AxisJointUnit](Structures-AxisJointUnit) | Unpacks the unit bits of the robot joints (linear or rotary) from a byte of the telegram. |
| `ByteToAxisJointUsed(AxisJointUsed: BYTE)`<br>→ [AxisJointUsed](Structures-AxisJointUsed) | Unpacks the flags of the used robot joints from a byte of the telegram. |
| `ByteToFragmentAction(FragmentAction: BYTE)`<br>→ [FragmentAction](Structures-FragmentAction) | Unpacks the fragment action bits of a telegram fragment header. |
| `ByteToVersion(Value: BYTE)`<br>→ [VersionStruct](Structures-VersionStruct) | Unpacks a version byte of the telegram: major version in bits 5..7, minor version in bits 0..4. |
| `CIRC_MODE_TO_STRING(Value: CircMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [CircMode](Enumerations-CircMode) as text, e.g. `NAME (0)`. |
| `CIRC_PLANE_TO_STRING(Value: CircPlane)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [CircPlane](Enumerations-CircPlane) as text, e.g. `NAME (0)`. |
| `CMD_MESSAGE_STATE_TO_STRING(Value: CmdMessageState)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [CmdMessageState](Enumerations-CmdMessageState) as text, e.g. `NAME (0)`. |
| `CMD_TYPE_TO_STRING(Value: CmdType)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [CmdType](Enumerations-CmdType) as text, e.g. `NAME (0)`. |
| `COLLISION_REACTION_MODE_TO_STRING(Value: CollisionReactionMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [CollisionReactionMode](Enumerations-CollisionReactionMode) as text, e.g. `NAME (0)`. |
| `CombineBytesToUint(HiByte: BYTE, LoByte: BYTE)`<br>→ [UINT](Reference-ElementaryDataTypes) | Joins a high and a low byte into a UINT. |
| `CombineHalfBytes(HalfByteHi: BYTE, HalfByteLo: BYTE)`<br>→ [USINT](Reference-ElementaryDataTypes) | Joins two values 0..15 into one byte (HalfByteHi in bits 4..7). |
| `CombineHalfSints(HalfSintHi: SINT, HalfSintLo: SINT)`<br>→ [USINT](Reference-ElementaryDataTypes) | Joins two small signed numbers (e.g. turn numbers) into one byte, each as sign and magnitude in four bits. |
| `CONNECTION_MODE_TO_STRING(Value: ConnectionMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ConnectionMode](Enumerations-ConnectionMode) as text, e.g. `NAME (0)`. |
| `CONVEYOR_TYPE_TO_STRING(Value: ConveyorType)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ConveyorType](Enumerations-ConveyorType) as text, e.g. `NAME (0)`. |
| `DATA_ENABLE_SYNC_TO_STRING(Value: DataEnableSync)`<br>→ [STRING](Reference-ElementaryDataTypes) | The flags of the data to be synchronized as readable text. |
| `DATA_IN_SYNC_TO_STRING(Value: DataInSync)`<br>→ [STRING](Reference-ElementaryDataTypes) | The flags of the synchronized data as readable text. |
| `DATA_TYPE_TO_STRING(Value: DataType)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [DataType](Enumerations-DataType) as text, e.g. `NAME (0)`. |
| `DATE_TO_IEC_DATE(Value: DATE)`<br>→ [IEC_DATE](Structures-IEC_DATE) | Converts a DATE into the date structure of the telegram (year, month, day). |
| `DEFINITION_MODE_TO_STRING(Value: DefinitionMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [DefinitionMode](Enumerations-DefinitionMode) as text, e.g. `NAME (0)`. |
| `DETECTION_MODE_TO_STRING(Value: DetectionMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [DetectionMode](Enumerations-DetectionMode) as text, e.g. `NAME (0)`. |
| `DwordToRaStatusWord(Value: DWORD)`<br>→ [RaStatusWord](Structures-RaStatusWord) | Unpacks the status word of the robot arm from the telegram. |
| `ERROR_REACTION_TO_STRING(Value: ErrorReaction)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ErrorReaction](Enumerations-ErrorReaction) as text, e.g. `NAME (0)`. |
| `ERROR_TRIGGER_MODE_TO_STRING(Value: ErrorTriggerMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ErrorTriggerMode](Enumerations-ErrorTriggerMode) as text, e.g. `NAME (0)`. |
| `EXECUTION_MODE_TO_STRING(Value: ExecutionMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ExecutionMode](Enumerations-ExecutionMode) as text, e.g. `NAME (0)`. |
| `EXTERNAL_AXES_FLAGS_TO_STRING(Value: ExternalAxesFlags)`<br>→ [STRING](Reference-ElementaryDataTypes) | The flags of the external axes as readable text. |
| `FRAGMENT_ACTION_TO_STRING(FragmentAction: BYTE)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of `BYTE` as text, e.g. `NAME (0)`. |
| `FragmentActionToByte(FragmentAction: FragmentAction)`<br>→ [BYTE](Reference-ElementaryDataTypes) | Packs the fragment action of a telegram fragment header into a byte. |
| `FRAME_CALCULATION_MODE_TO_STRING(Value: FrameCalculationMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [FrameCalculationMode](Enumerations-FrameCalculationMode) as text, e.g. `NAME (0)`. |
| `IEC_DATE_TO_DATE(Value: IEC_DATE)`<br>→ [DATE](Reference-ElementaryDataTypes) | Converts the date structure of the telegram into a DATE. |
| `IEC_DATE_TO_STRING(Value: IEC_DATE)`<br>→ [STRING](Reference-ElementaryDataTypes) | A date of the telegram as text. |
| `IEC_TIME_TO_STRING(Value: IEC_TIME)`<br>→ [STRING](Reference-ElementaryDataTypes) | A time of the telegram as text. |
| `IEC_TIME_TO_TIME(Value: IEC_TIME)`<br>→ [TOD](Reference-ElementaryDataTypes) | Converts the time structure of the telegram into a time of day. |
| `IEC_TIMESTAMP_TO_DT(Value: IEC_TIMESTAMP)`<br>→ [DT](Reference-ElementaryDataTypes) | Converts a time stamp of the telegram into DATE_AND_TIME. |
| `IEC_TIMESTAMP_TO_SYSTEMTIME(Value: IEC_TIMESTAMP)`<br>→ [SystemTime](Structures-SystemTime) | Converts a time stamp of the telegram into the SystemTime structure. |
| `INTERPOLATION_MODE_TO_STRING(Value: InterpolationMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [InterpolationMode](Enumerations-InterpolationMode) as text, e.g. `NAME (0)`. |
| `JOG_CONTROL_TO_STRING(Value: JogControl)`<br>→ [STRING](Reference-ElementaryDataTypes) | The direction bits of a jog command as readable text. |
| `JOG_MODE_TO_STRING(Value: JogMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [JogMode](Enumerations-JogMode) as text, e.g. `NAME (0)`. |
| `LIMIT_MODE_TO_STRING(Value: LimitMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [LimitMode](Enumerations-LimitMode) as text, e.g. `NAME (0)`. |
| `LOAD_MEASUREMENT_MODE_TO_STRING(Value: LoadMeasurementMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [LoadMeasurementMode](Enumerations-LoadMeasurementMode) as text, e.g. `NAME (0)`. |
| `LOAD_MEASUREMENT_STEPS_TO_STRING(Value: LoadMeasurementSteps)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [LoadMeasurementSteps](Enumerations-LoadMeasurementSteps) as text, e.g. `NAME (0)`. |
| `LOG_LEVEL_TO_STRING(Value: LogLevel)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [LogLevel](Enumerations-LogLevel) as text, e.g. `NAME (0)`. |
| `LOGON_MODE_TO_STRING(Value: LogonMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [LogonMode](Enumerations-LogonMode) as text, e.g. `NAME (0)`. |
| `MEASUREING_UNIT_MODE_TO_STRING(Value: MeasuringUnitMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | A MeasuringUnitMode value as text; the library contains this function in two spellings (see MEASURING_UNIT_MODE_TO_STRING). |
| `MEASURING_IO_MODE_TO_STRING(Value: MeasuringIoMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [MeasuringIoMode](Enumerations-MeasuringIoMode) as text, e.g. `NAME (0)`. |
| `MEASURING_UNIT_MODE_TO_STRING(Value: MeasuringUnitMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [MeasuringUnitMode](Enumerations-MeasuringUnitMode) as text, e.g. `NAME (0)`. |
| `MESSAGE_CODE_TO_STRING(MessageCode: DWORD)`<br>→ [STRING(MESSAGE_TEXT_LEN)](Reference-ElementaryDataTypes) | The description of an error, warning or info code as text. |
| `MESSAGE_LEVEL_TO_STRING(Value: MessageLevel)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [MessageLevel](Enumerations-MessageLevel) as text, e.g. `NAME (0)`. |
| `MESSAGE_TYPE_TO_STRING(Value: MessageType, AlignString: BOOL)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [MessageType](Enumerations-MessageType) as text, e.g. `NAME (0)`. |
| `OPERATION_MODE_TO_STRING(Value: OperationMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [OperationMode](Enumerations-OperationMode) as text, e.g. `NAME (0)`. |
| `ORI_MODE_TO_STRING(Value: OriMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [OriMode](Enumerations-OriMode) as text, e.g. `NAME (0)`. |
| `PATH_CHOICE_TO_STRING(Value: PathChoice)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [PathChoice](Enumerations-PathChoice) as text, e.g. `NAME (0)`. |
| `PERCENT_INT_TO_REAL(Value: INT, IsOptional: BOOL)`<br>→ [REAL](Reference-ElementaryDataTypes) | Converts a rate of the telegram (INT, hundredths of a percent) into percent; with IsOptional the value 'not set' becomes -1. |
| `PERCENT_UINT_TO_REAL(Value: UINT, IsOptional: BOOL)`<br>→ [REAL](Reference-ElementaryDataTypes) | Converts a rate of the telegram (UINT, hundredths of a percent) into percent; with IsOptional the value 'not set' becomes -1. |
| `PlcOptionalCyclicToUint(OptionalCyclic: AxesGroupParameterPlcOptionalCyclic)`<br>→ [UINT](Reference-ElementaryDataTypes) | Packs the selection of the optional cyclic data PLC to robot into the bit list of the telegram header. |
| `PROCESSING_MODE_TO_STRING(Value: ProcessingMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ProcessingMode](Enumerations-ProcessingMode) as text, e.g. `NAME (0)`. |
| `REAL_TO_PERCENT_INT(Value: REAL, IsOptional: BOOL)`<br>→ [INT](Reference-ElementaryDataTypes) | Converts a rate in percent into the telegram format (INT, hundredths of a percent); -1 means 'not set'. |
| `REAL_TO_PERCENT_UINT(Value: REAL, IsOptional: BOOL)`<br>→ [UINT](Reference-ElementaryDataTypes) | Converts a rate in percent into the telegram format (UINT, hundredths of a percent); -1 means 'not set'. |
| `REFERENCE_ELEMENT_TO_STRING(Value: ReferenceElement)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ReferenceElement](Enumerations-ReferenceElement) as text, e.g. `NAME (0)`. |
| `REFERENCE_TYPE_TO_STRING(Value: ReferenceType)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ReferenceType](Enumerations-ReferenceType) as text, e.g. `NAME (0)`. |
| `RESISTANT_FORCE_MODE_TO_STRING(Value: ResistanceForceMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ResistanceForceMode](Enumerations-ResistanceForceMode) as text, e.g. `NAME (0)`. |
| `RETURN_MODE_TO_STRING(Value: ReturnMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ReturnMode](Enumerations-ReturnMode) as text, e.g. `NAME (0)`. |
| `RobOptionalCyclicToUint(OptionalCyclic: AxesGroupParameterRobOptionalCyclic)`<br>→ [UINT](Reference-ElementaryDataTypes) | Packs the selection of the optional cyclic data robot to PLC into the bit list of the telegram header. |
| `ROBOT_AXES_FLAGS_TO_STRING(Value: RobotAxesFlags)`<br>→ [STRING](Reference-ElementaryDataTypes) | The flags of the robot joints as readable text. |
| `SENSOR_CONNECTION_MODE_TO_STRING(Value: SensorConnectionMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [SensorConnectionMode](Enumerations-SensorConnectionMode) as text, e.g. `NAME (0)`. |
| `SEQUENCE_FLAG_TO_STRING(Value: SequenceFlag)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [SequenceFlag](Enumerations-SequenceFlag) as text, e.g. `NAME (0)`. |
| `SEVERITY_TO_STRING(Value: Severity, AlignString: BOOL)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [Severity](Enumerations-Severity) as text, e.g. `NAME (0)`. |
| `SIGN_MAGNITUDE_TO_TURN(Value: BYTE, Bits: USINT)`<br>→ [SINT](Reference-ElementaryDataTypes) | Reads a turn number stored as sign and magnitude in the given number of bits. |
| `SINGULARITY_AVOIDANCE_MODE_TO_STRING(Value: SingularityAvoidanceMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [SingularityAvoidanceMode](Enumerations-SingularityAvoidanceMode) as text, e.g. `NAME (0)`. |
| `SPLINE_MODE_TO_STRING(Value: SplineMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [SplineMode](Enumerations-SplineMode) as text, e.g. `NAME (0)`. |
| `STEP_MODE_TO_STRING(Value: StepMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [StepMode](Enumerations-StepMode) as text, e.g. `NAME (0)`. |
| `STOP_MODE_TO_STRING(Value: StopMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [StopMode](Enumerations-StopMode) as text, e.g. `NAME (0)`. |
| `SYNC_IN_MODE_TO_STRING(Value: SyncInMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [SyncInMode](Enumerations-SyncInMode) as text, e.g. `NAME (0)`. |
| `SYNC_MODE_TO_STRING(Value: SyncMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [SyncMode](Enumerations-SyncMode) as text, e.g. `NAME (0)`. |
| `SYNC_REACTION_TO_STRING(Value: SyncReaction)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [SyncReaction](Enumerations-SyncReaction) as text, e.g. `NAME (0)`. |
| `SYNC_TIME_TO_STRING(Value: SyncTime)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [SyncTime](Enumerations-SyncTime) as text, e.g. `NAME (0)`. |
| `SyncModesToDataEnableSync(Value: SynchronizationModes)`<br>→ [DataEnableSync](Structures-DataEnableSync) | Derives from the synchronization modes which data (tools, frames, loads, ...) are synchronized. |
| `SYSTEMTIME_TO_IEC_TIMESTAMP(SystemTime: SystemTime)`<br>→ [IEC_TIMESTAMP](Structures-IEC_TIMESTAMP) | Converts a SystemTime structure into a time stamp of the telegram. |
| `TELEGRAM_CONTROL_TO_STRING(Control: ControlHalfByte)`<br>→ [STRING](Reference-ElementaryDataTypes) | The control half-byte of the telegram as readable text. |
| `TELEGRAM_STATE_TO_STRING(State: TelegramState)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [TelegramState](Enumerations-TelegramState) as text, e.g. `NAME (0)`. |
| `THRESHOLD_MODE_TO_STRING(Value: ThresholdMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ThresholdMode](Enumerations-ThresholdMode) as text, e.g. `NAME (0)`. |
| `TIME_TO_IEC_TIME(Value: TOD)`<br>→ [IEC_TIME](Structures-IEC_TIME) | Converts a time of day into the time structure of the telegram. |
| `TOOL_CALCULATION_MODE_TO_STRING(Value: ToolCalculationMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [ToolCalculationMode](Enumerations-ToolCalculationMode) as text, e.g. `NAME (0)`. |
| `TRAJECTORY_MODE_TO_STRING(Value: TrajectoryMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [TrajectoryMode](Enumerations-TrajectoryMode) as text, e.g. `NAME (0)`. |
| `TRANSFORM_MODE_TO_STRING(Value: TransformMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [TransformMode](Enumerations-TransformMode) as text, e.g. `NAME (0)`. |
| `TRIGGER_CONDITION_TO_STRING(Value: TriggerCondition)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [TriggerCondition](Enumerations-TriggerCondition) as text, e.g. `NAME (0)`. |
| `TRIGGER_MODE_IO_TO_STRING(Value: TriggerModeIo)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [TriggerModeIo](Enumerations-TriggerModeIo) as text, e.g. `NAME (0)`. |
| `TRIGGER_MODE_LIMIT_TO_STRING(Value: TriggerModeLimit)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [TriggerModeLimit](Enumerations-TriggerModeLimit) as text, e.g. `NAME (0)`. |
| `TRIGGER_MODE_MEASUREMENT_TO_STRING(Value: TriggerModeMeasurement)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [TriggerModeMeasurement](Enumerations-TriggerModeMeasurement) as text, e.g. `NAME (0)`. |
| `TRIGGER_REACTION_MODE_TO_STRING(Value: TriggerReactionMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [TriggerReactionMode](Enumerations-TriggerReactionMode) as text, e.g. `NAME (0)`. |
| `TURN_MODE_TO_STRING(Value: TurnMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [TurnMode](Enumerations-TurnMode) as text, e.g. `NAME (0)`. |
| `TURN_TO_SIGN_MAGNITUDE(Turns: SINT, Bits: USINT)`<br>→ [BYTE](Reference-ElementaryDataTypes) | Stores a turn number as sign and magnitude in the given number of bits. |
| `UNIT_LIMIT_AXIS_TO_STRING(Value: UnitLimitAxis)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [UnitLimitAxis](Enumerations-UnitLimitAxis) as text, e.g. `NAME (0)`. |
| `VALID_REAL_TO_STRING(Value: REAL)`<br>→ [STRING](Reference-ElementaryDataTypes) | A REAL as text; an invalid number (e.g. NaN) gives 'NaN'. |
| `VersionToByte(Value: VersionStruct)`<br>→ [BYTE](Reference-ElementaryDataTypes) | Packs major and minor version into one byte of the telegram (the inverse of ByteToVersion). |
| `WORD_TO_STRING_BIN(Value: WORD)`<br>→ [STRING](Reference-ElementaryDataTypes) | A word as text of sixteen binary digits. |
| `WORD_TO_STRING_HEX(Value: WORD)`<br>→ [STRING](Reference-ElementaryDataTypes) | A word as hexadecimal text. |
| `WordToArmConfigElbow(Value: WORD)`<br>→ [ArmConfigElbow](Enumerations-ArmConfigElbow) | Reads the elbow configuration from a word of the telegram. |
| `WordToArmConfigShoulder(Value: WORD)`<br>→ [ArmConfigShoulder](Enumerations-ArmConfigShoulder) | Reads the shoulder configuration from a word of the telegram. |
| `WordToArmConfigWrist(Value: WORD)`<br>→ [ArmConfigWrist](Enumerations-ArmConfigWrist) | Reads the wrist configuration from a word of the telegram. |
| `WORK_AREA_REACTION_MODE_TO_STRING(Value: WorkAreaReactionMode)`<br>→ [STRING](Reference-ElementaryDataTypes) | The value of [WorkAreaReactionMode](Enumerations-WorkAreaReactionMode) as text, e.g. `NAME (0)`. |

## String

<a id="string"></a>

| Function<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|
| `StrPadRight(Str: STRING(255), SubStr: STRING(255), Length: INT)`<br>→ [STRING(255)](Reference-ElementaryDataTypes) | Fills a string on the right with SubStr up to the total length Length. |
| `StrReplace(Str: STRING(255), SubStr1: STRING(255), SubStr2: STRING(255))`<br>→ [STRING(255)](Reference-ElementaryDataTypes) | Replaces every occurrence of SubStr1 in Str by SubStr2. |

## Swap

<a id="swap"></a>

Change the byte order of a value. The library uses them when `RobotLibraryParameter.SWAP_BYTE_ORDER`
is TRUE.

| Function<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Description<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|
| `GetHalfeByteHi(Value: BYTE)`<br>→ [BYTE](Reference-ElementaryDataTypes) | Upper four bits (bits 4..7) of a byte, as a value 0..15. |
| `GetHalfeByteLo(Value: BYTE)`<br>→ [BYTE](Reference-ElementaryDataTypes) | Lower four bits (bits 0..3) of a byte, as a value 0..15. |
| `SwapBytes(pValue: POINTER TO BYTE, Size: UDINT)` | Reverses the byte order of a memory area in place (pointer and size in bytes). |
| `SwapDword(Value: DWORD)`<br>→ [DWORD](Reference-ElementaryDataTypes) | The [DWORD](Reference-ElementaryDataTypes) value with its byte order reversed (telegram byte order). |
| `SwapIecDate(Value: IEC_DATE)`<br>→ [IEC_DATE](Structures-IEC_DATE) | The [IEC_DATE](Structures-IEC_DATE) value with its byte order reversed (telegram byte order). |
| `SwapIecTime(Value: TOD)`<br>→ [TOD](Reference-ElementaryDataTypes) | The [TOD](Reference-ElementaryDataTypes) value with its byte order reversed (telegram byte order). |
| `SwapInt(Value: INT)`<br>→ [INT](Reference-ElementaryDataTypes) | The [INT](Reference-ElementaryDataTypes) value with its byte order reversed (telegram byte order). |
| `SwapReal(Value: REAL)`<br>→ [REAL](Reference-ElementaryDataTypes) | The [REAL](Reference-ElementaryDataTypes) value with its byte order reversed (telegram byte order). |
| `SwapUdint(Value: UDINT)`<br>→ [UDINT](Reference-ElementaryDataTypes) | The [UDINT](Reference-ElementaryDataTypes) value with its byte order reversed (telegram byte order). |
| `SwapUint(Value: UINT)`<br>→ [UINT](Reference-ElementaryDataTypes) | The [UINT](Reference-ElementaryDataTypes) value with its byte order reversed (telegram byte order). |
| `SwapWord(Value: UINT)`<br>→ [WORD](Reference-ElementaryDataTypes) | The [UINT](Reference-ElementaryDataTypes) value with its byte order reversed (telegram byte order). |
