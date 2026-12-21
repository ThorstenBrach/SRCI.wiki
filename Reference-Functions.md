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

- **C++:** the functions have the same names, with one header each in the same folders
  (`srci/functions/...`). Texts are returned as `STRING<n>`:

```cpp
#include "srci/functions/Convert/TO_STRING/ABORTING_MODE_TO_STRING.hpp"

int main() {
    std::printf("%s\n", ABORTING_MODE_TO_STRING(AbortingMode::BUFFER).c_str());   // BUFFER (0)
}
```

## Check

<a id="check"></a>

Compare two data sets, e.g. the tool data in the PLC with the data read from the robot.

<table>
<tr><th width="380">Function</th><th width="436">Description</th></tr>
<tr><td><code>IsDefaultDynamicsEqual(Data1: DefaultDynamics, Data2: DefaultDynamics, IgnoreTimestamp: BOOL)</code><br>→ <a href="Reference-ElementaryDataTypes">BOOL</a></td><td>TRUE if both <a href="Structures-DefaultDynamics">DefaultDynamics</a> values are equal; with <code>IgnoreTimestamp</code> the time stamps are not compared.</td></tr>
<tr><td><code>IsFrameDataEqual(Data1: FrameData, Data2: FrameData, IgnoreTimestamp: BOOL)</code><br>→ <a href="Reference-ElementaryDataTypes">BOOL</a></td><td>TRUE if both <a href="Structures-FrameData">FrameData</a> values are equal; with <code>IgnoreTimestamp</code> the time stamps are not compared.</td></tr>
<tr><td><code>IsLoadDataEqual(Data1: LoadData, Data2: LoadData, IgnoreTimestamp: BOOL)</code><br>→ <a href="Reference-ElementaryDataTypes">BOOL</a></td><td>TRUE if both <a href="Structures-LoadData">LoadData</a> values are equal; with <code>IgnoreTimestamp</code> the time stamps are not compared.</td></tr>
<tr><td><code>IsReferenceDynamicsEqual(Data1: ReferenceDynamics, Data2: ReferenceDynamics, IgnoreTimestamp: BOOL)</code><br>→ <a href="Reference-ElementaryDataTypes">BOOL</a></td><td>TRUE if both <a href="Structures-ReferenceDynamics">ReferenceDynamics</a> values are equal; with <code>IgnoreTimestamp</code> the time stamps are not compared.</td></tr>
<tr><td><code>IsSwLimitsEqual(Data1: SWLimits, Data2: SWLimits, IgnoreTimestamp: BOOL)</code><br>→ <a href="Reference-ElementaryDataTypes">BOOL</a></td><td>TRUE if both <a href="Structures-SWLimits">SWLimits</a> values are equal; with <code>IgnoreTimestamp</code> the time stamps are not compared.</td></tr>
<tr><td><code>IsToolDataEqual(Data1: ToolData, Data2: ToolData, IgnoreTimestamp: BOOL)</code><br>→ <a href="Reference-ElementaryDataTypes">BOOL</a></td><td>TRUE if both <a href="Structures-ToolData">ToolData</a> values are equal; with <code>IgnoreTimestamp</code> the time stamps are not compared.</td></tr>
<tr><td><code>IsWorkAreaEqual(Data1: RobotWorkAreaData, Data2: RobotWorkAreaData, IgnoreTimestamp: BOOL)</code><br>→ <a href="Reference-ElementaryDataTypes">BOOL</a></td><td>TRUE if both <a href="Structures-RobotWorkAreaData">RobotWorkAreaData</a> values are equal; with <code>IgnoreTimestamp</code> the time stamps are not compared.</td></tr>
</table>

## Common

<a id="common"></a>

Timer helpers used by the step chains of the blocks.

<table>
<tr><th width="380">Function</th><th width="436">Description</th></tr>
<tr><td><code>CheckTimeout(rTimer: REFERENCE TO TON)</code><br>→ <a href="Reference-ElementaryDataTypes">DINT</a></td><td>Calls the given timer and returns OK when its time is over, otherwise RUNNING.</td></tr>
<tr><td><code>SetTimeout(PT: TIME, rTimer: REFERENCE TO TON)</code><br>→ <a href="Reference-ElementaryDataTypes">DINT</a></td><td>Restarts the given timer with the time PT and returns OK.</td></tr>
</table>

## Convert

<a id="convert"></a>

Conversions between the data types of the library and the format of the telegram, and texts of
enumeration values (`<ENUMERATION>_TO_STRING`, result like `BUFFER (0)`).

<table>
<tr><th width="380">Function</th><th width="436">Description</th></tr>
<tr><td><code>ABORTING_MODE_TO_STRING(Value: AbortingMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-AbortingMode">AbortingMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>ALARM_MESSAGE_TO_STRING(Message: AlarmMessage)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING(MESSAGE_TEXT_LEN)</a></td><td>A message of the message buffer as one line of text.</td></tr>
<tr><td><code>AREA_TYPE_TO_STRING(Value: AreaType)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-AreaType">AreaType</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>ARM_CONFIG_ELBOW_TO_STRING(Value: ArmConfigElbow)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ArmConfigElbow">ArmConfigElbow</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>ARM_CONFIG_SHOULDER_TO_STRING(Value: ArmConfigShoulder)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ArmConfigShoulder">ArmConfigShoulder</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>ARM_CONFIG_TO_STRING(Value: ArmConfigParameter)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>A robot configuration (shoulder, elbow, wrist) as readable text.</td></tr>
<tr><td><code>ARM_CONFIG_WRIST_TO_STRING(Value: ArmConfigWrist)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ArmConfigWrist">ArmConfigWrist</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>ArmConfigParameterToBytes(Value: ArmConfigParameter)</code><br>→ ARRAY[0..1] OF<br><a href="Reference-ElementaryDataTypes">BYTE</a></td><td>Packs a robot configuration (shoulder, elbow, wrist) into the two bytes of the telegram.</td></tr>
<tr><td><code>BLENDING_MODE_TO_STRING(Value: BlendingMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-BlendingMode">BlendingMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>BYTE_TO_STRING_BIN(Value: BYTE)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>A byte as text of eight binary digits.</td></tr>
<tr><td><code>BytesToRCSupportedFunctions(Bytes: ARRAY[0..18] OF BYTE)</code><br>→ <a href="Structures-RCSupportedFunctions">RCSupportedFunctions</a></td><td>Unpacks the bit list of the functions supported by the robot controller.</td></tr>
<tr><td><code>ByteToAxisExternalUnit(AxisExternalUnit: BYTE)</code><br>→ <a href="Structures-AxisExternalUnit">AxisExternalUnit</a></td><td>Unpacks the unit bits of the external axes (linear or rotary) from a byte of the telegram.</td></tr>
<tr><td><code>ByteToAxisExternalUsed(AxisExternalUsed: BYTE)</code><br>→ <a href="Structures-AxisExternalUsed">AxisExternalUsed</a></td><td>Unpacks the flags of the used external axes from a byte of the telegram.</td></tr>
<tr><td><code>ByteToAxisJointUnit(AxisJointUnit: BYTE)</code><br>→ <a href="Structures-AxisJointUnit">AxisJointUnit</a></td><td>Unpacks the unit bits of the robot joints (linear or rotary) from a byte of the telegram.</td></tr>
<tr><td><code>ByteToAxisJointUsed(AxisJointUsed: BYTE)</code><br>→ <a href="Structures-AxisJointUsed">AxisJointUsed</a></td><td>Unpacks the flags of the used robot joints from a byte of the telegram.</td></tr>
<tr><td><code>ByteToFragmentAction(FragmentAction: BYTE)</code><br>→ <a href="Structures-FragmentAction">FragmentAction</a></td><td>Unpacks the fragment action bits of a telegram fragment header.</td></tr>
<tr><td><code>ByteToVersion(Value: BYTE)</code><br>→ <a href="Structures-VersionStruct">VersionStruct</a></td><td>Unpacks a version byte of the telegram: major version in bits 5..7, minor version in bits 0..4.</td></tr>
<tr><td><code>CIRC_MODE_TO_STRING(Value: CircMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-CircMode">CircMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>CIRC_PLANE_TO_STRING(Value: CircPlane)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-CircPlane">CircPlane</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>CMD_MESSAGE_STATE_TO_STRING(Value: CmdMessageState)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-CmdMessageState">CmdMessageState</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>CMD_TYPE_TO_STRING(Value: CmdType)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-CmdType">CmdType</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>COLLISION_REACTION_MODE_TO_STRING(Value: CollisionReactionMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-CollisionReactionMode">CollisionReactionMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>CombineBytesToUint(HiByte: BYTE, LoByte: BYTE)</code><br>→ <a href="Reference-ElementaryDataTypes">UINT</a></td><td>Joins a high and a low byte into a UINT.</td></tr>
<tr><td><code>CombineHalfBytes(HalfByteHi: BYTE, HalfByteLo: BYTE)</code><br>→ <a href="Reference-ElementaryDataTypes">USINT</a></td><td>Joins two values 0..15 into one byte (HalfByteHi in bits 4..7).</td></tr>
<tr><td><code>CombineHalfSints(HalfSintHi: SINT, HalfSintLo: SINT)</code><br>→ <a href="Reference-ElementaryDataTypes">USINT</a></td><td>Joins two small signed numbers (e.g. turn numbers) into one byte, each as sign and magnitude in four bits.</td></tr>
<tr><td><code>CONNECTION_MODE_TO_STRING(Value: ConnectionMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ConnectionMode">ConnectionMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>CONVEYOR_TYPE_TO_STRING(Value: ConveyorType)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ConveyorType">ConveyorType</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>DATA_ENABLE_SYNC_TO_STRING(Value: DataEnableSync)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The flags of the data to be synchronized as readable text.</td></tr>
<tr><td><code>DATA_IN_SYNC_TO_STRING(Value: DataInSync)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The flags of the synchronized data as readable text.</td></tr>
<tr><td><code>DATA_TYPE_TO_STRING(Value: DataType)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-DataType">DataType</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>DATE_TO_IEC_DATE(Value: DATE)</code><br>→ <a href="Structures-IEC_DATE">IEC_DATE</a></td><td>Converts a DATE into the date structure of the telegram (year, month, day).</td></tr>
<tr><td><code>DEFINITION_MODE_TO_STRING(Value: DefinitionMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-DefinitionMode">DefinitionMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>DETECTION_MODE_TO_STRING(Value: DetectionMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-DetectionMode">DetectionMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>DwordToRaStatusWord(Value: DWORD)</code><br>→ <a href="Structures-RaStatusWord">RaStatusWord</a></td><td>Unpacks the status word of the robot arm from the telegram.</td></tr>
<tr><td><code>ERROR_REACTION_TO_STRING(Value: ErrorReaction)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ErrorReaction">ErrorReaction</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>ERROR_TRIGGER_MODE_TO_STRING(Value: ErrorTriggerMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ErrorTriggerMode">ErrorTriggerMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>EXECUTION_MODE_TO_STRING(Value: ExecutionMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ExecutionMode">ExecutionMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>EXTERNAL_AXES_FLAGS_TO_STRING(Value: ExternalAxesFlags)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The flags of the external axes as readable text.</td></tr>
<tr><td><code>FRAGMENT_ACTION_TO_STRING(FragmentAction: BYTE)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <code>BYTE</code> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>FragmentActionToByte(FragmentAction: FragmentAction)</code><br>→ <a href="Reference-ElementaryDataTypes">BYTE</a></td><td>Packs the fragment action of a telegram fragment header into a byte.</td></tr>
<tr><td><code>FRAME_CALCULATION_MODE_TO_STRING(Value: FrameCalculationMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-FrameCalculationMode">FrameCalculationMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>IEC_DATE_TO_DATE(Value: IEC_DATE)</code><br>→ <a href="Reference-ElementaryDataTypes">DATE</a></td><td>Converts the date structure of the telegram into a DATE.</td></tr>
<tr><td><code>IEC_DATE_TO_STRING(Value: IEC_DATE)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>A date of the telegram as text.</td></tr>
<tr><td><code>IEC_TIME_TO_STRING(Value: IEC_TIME)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>A time of the telegram as text.</td></tr>
<tr><td><code>IEC_TIME_TO_TIME(Value: IEC_TIME)</code><br>→ <a href="Reference-ElementaryDataTypes">TOD</a></td><td>Converts the time structure of the telegram into a time of day.</td></tr>
<tr><td><code>IEC_TIMESTAMP_TO_DT(Value: IEC_TIMESTAMP)</code><br>→ <a href="Reference-ElementaryDataTypes">DT</a></td><td>Converts a time stamp of the telegram into DATE_AND_TIME.</td></tr>
<tr><td><code>IEC_TIMESTAMP_TO_SYSTEMTIME(Value: IEC_TIMESTAMP)</code><br>→ <a href="Structures-SystemTime">SystemTime</a></td><td>Converts a time stamp of the telegram into the SystemTime structure.</td></tr>
<tr><td><code>INTERPOLATION_MODE_TO_STRING(Value: InterpolationMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-InterpolationMode">InterpolationMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>JOG_CONTROL_TO_STRING(Value: JogControl)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The direction bits of a jog command as readable text.</td></tr>
<tr><td><code>JOG_MODE_TO_STRING(Value: JogMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-JogMode">JogMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>LIMIT_MODE_TO_STRING(Value: LimitMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-LimitMode">LimitMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>LOAD_MEASUREMENT_MODE_TO_STRING(Value: LoadMeasurementMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-LoadMeasurementMode">LoadMeasurementMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>LOAD_MEASUREMENT_STEPS_TO_STRING(Value: LoadMeasurementSteps)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-LoadMeasurementSteps">LoadMeasurementSteps</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>LOG_LEVEL_TO_STRING(Value: LogLevel)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-LogLevel">LogLevel</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>LOGON_MODE_TO_STRING(Value: LogonMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-LogonMode">LogonMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>MEASUREING_UNIT_MODE_TO_STRING(Value: MeasuringUnitMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>A MeasuringUnitMode value as text; the library contains this function in two spellings (see MEASURING_UNIT_MODE_TO_STRING).</td></tr>
<tr><td><code>MEASURING_IO_MODE_TO_STRING(Value: MeasuringIoMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-MeasuringIoMode">MeasuringIoMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>MEASURING_UNIT_MODE_TO_STRING(Value: MeasuringUnitMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-MeasuringUnitMode">MeasuringUnitMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>MESSAGE_CODE_TO_STRING(MessageCode: DWORD)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING(MESSAGE_TEXT_LEN)</a></td><td>The description of an error, warning or info code as text.</td></tr>
<tr><td><code>MESSAGE_LEVEL_TO_STRING(Value: MessageLevel)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-MessageLevel">MessageLevel</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>MESSAGE_TYPE_TO_STRING(Value: MessageType, AlignString: BOOL)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-MessageType">MessageType</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>OPERATION_MODE_TO_STRING(Value: OperationMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-OperationMode">OperationMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>ORI_MODE_TO_STRING(Value: OriMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-OriMode">OriMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>PATH_CHOICE_TO_STRING(Value: PathChoice)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-PathChoice">PathChoice</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>PERCENT_INT_TO_REAL(Value: INT, IsOptional: BOOL)</code><br>→ <a href="Reference-ElementaryDataTypes">REAL</a></td><td>Converts a rate of the telegram (INT, hundredths of a percent) into percent; with IsOptional the value 'not set' becomes -1.</td></tr>
<tr><td><code>PERCENT_UINT_TO_REAL(Value: UINT, IsOptional: BOOL)</code><br>→ <a href="Reference-ElementaryDataTypes">REAL</a></td><td>Converts a rate of the telegram (UINT, hundredths of a percent) into percent; with IsOptional the value 'not set' becomes -1.</td></tr>
<tr><td><code>PlcOptionalCyclicToUint(OptionalCyclic: AxesGroupParameterPlcOptionalCyclic)</code><br>→ <a href="Reference-ElementaryDataTypes">UINT</a></td><td>Packs the selection of the optional cyclic data PLC to robot into the bit list of the telegram header.</td></tr>
<tr><td><code>PROCESSING_MODE_TO_STRING(Value: ProcessingMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ProcessingMode">ProcessingMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>REAL_TO_PERCENT_INT(Value: REAL, IsOptional: BOOL)</code><br>→ <a href="Reference-ElementaryDataTypes">INT</a></td><td>Converts a rate in percent into the telegram format (INT, hundredths of a percent); -1 means 'not set'.</td></tr>
<tr><td><code>REAL_TO_PERCENT_UINT(Value: REAL, IsOptional: BOOL)</code><br>→ <a href="Reference-ElementaryDataTypes">UINT</a></td><td>Converts a rate in percent into the telegram format (UINT, hundredths of a percent); -1 means 'not set'.</td></tr>
<tr><td><code>REFERENCE_ELEMENT_TO_STRING(Value: ReferenceElement)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ReferenceElement">ReferenceElement</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>REFERENCE_TYPE_TO_STRING(Value: ReferenceType)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ReferenceType">ReferenceType</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>RESISTANT_FORCE_MODE_TO_STRING(Value: ResistanceForceMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ResistanceForceMode">ResistanceForceMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>RETURN_MODE_TO_STRING(Value: ReturnMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ReturnMode">ReturnMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>RobOptionalCyclicToUint(OptionalCyclic: AxesGroupParameterRobOptionalCyclic)</code><br>→ <a href="Reference-ElementaryDataTypes">UINT</a></td><td>Packs the selection of the optional cyclic data robot to PLC into the bit list of the telegram header.</td></tr>
<tr><td><code>ROBOT_AXES_FLAGS_TO_STRING(Value: RobotAxesFlags)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The flags of the robot joints as readable text.</td></tr>
<tr><td><code>SENSOR_CONNECTION_MODE_TO_STRING(Value: SensorConnectionMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-SensorConnectionMode">SensorConnectionMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>SEQUENCE_FLAG_TO_STRING(Value: SequenceFlag)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-SequenceFlag">SequenceFlag</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>SEVERITY_TO_STRING(Value: Severity, AlignString: BOOL)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-Severity">Severity</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>SIGN_MAGNITUDE_TO_TURN(Value: BYTE, Bits: USINT)</code><br>→ <a href="Reference-ElementaryDataTypes">SINT</a></td><td>Reads a turn number stored as sign and magnitude in the given number of bits.</td></tr>
<tr><td><code>SINGULARITY_AVOIDANCE_MODE_TO_STRING(Value: SingularityAvoidanceMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-SingularityAvoidanceMode">SingularityAvoidanceMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>SPLINE_MODE_TO_STRING(Value: SplineMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-SplineMode">SplineMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>STEP_MODE_TO_STRING(Value: StepMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-StepMode">StepMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>STOP_MODE_TO_STRING(Value: StopMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-StopMode">StopMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>SYNC_IN_MODE_TO_STRING(Value: SyncInMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-SyncInMode">SyncInMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>SYNC_MODE_TO_STRING(Value: SyncMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-SyncMode">SyncMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>SYNC_REACTION_TO_STRING(Value: SyncReaction)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-SyncReaction">SyncReaction</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>SYNC_TIME_TO_STRING(Value: SyncTime)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-SyncTime">SyncTime</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>SyncModesToDataEnableSync(Value: SynchronizationModes)</code><br>→ <a href="Structures-DataEnableSync">DataEnableSync</a></td><td>Derives from the synchronization modes which data (tools, frames, loads, ...) are synchronized.</td></tr>
<tr><td><code>SYSTEMTIME_TO_IEC_TIMESTAMP(SystemTime: SystemTime)</code><br>→ <a href="Structures-IEC_TIMESTAMP">IEC_TIMESTAMP</a></td><td>Converts a SystemTime structure into a time stamp of the telegram.</td></tr>
<tr><td><code>TELEGRAM_CONTROL_TO_STRING(Control: ControlHalfByte)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The control half-byte of the telegram as readable text.</td></tr>
<tr><td><code>TELEGRAM_STATE_TO_STRING(State: TelegramState)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-TelegramState">TelegramState</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>THRESHOLD_MODE_TO_STRING(Value: ThresholdMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ThresholdMode">ThresholdMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>TIME_TO_IEC_TIME(Value: TOD)</code><br>→ <a href="Structures-IEC_TIME">IEC_TIME</a></td><td>Converts a time of day into the time structure of the telegram.</td></tr>
<tr><td><code>TOOL_CALCULATION_MODE_TO_STRING(Value: ToolCalculationMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-ToolCalculationMode">ToolCalculationMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>TRAJECTORY_MODE_TO_STRING(Value: TrajectoryMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-TrajectoryMode">TrajectoryMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>TRANSFORM_MODE_TO_STRING(Value: TransformMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-TransformMode">TransformMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>TRIGGER_CONDITION_TO_STRING(Value: TriggerCondition)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-TriggerCondition">TriggerCondition</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>TRIGGER_MODE_IO_TO_STRING(Value: TriggerModeIo)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-TriggerModeIo">TriggerModeIo</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>TRIGGER_MODE_LIMIT_TO_STRING(Value: TriggerModeLimit)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-TriggerModeLimit">TriggerModeLimit</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>TRIGGER_MODE_MEASUREMENT_TO_STRING(Value: TriggerModeMeasurement)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-TriggerModeMeasurement">TriggerModeMeasurement</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>TRIGGER_REACTION_MODE_TO_STRING(Value: TriggerReactionMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-TriggerReactionMode">TriggerReactionMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>TURN_MODE_TO_STRING(Value: TurnMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-TurnMode">TurnMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>TURN_TO_SIGN_MAGNITUDE(Turns: SINT, Bits: USINT)</code><br>→ <a href="Reference-ElementaryDataTypes">BYTE</a></td><td>Stores a turn number as sign and magnitude in the given number of bits.</td></tr>
<tr><td><code>UNIT_LIMIT_AXIS_TO_STRING(Value: UnitLimitAxis)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-UnitLimitAxis">UnitLimitAxis</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
<tr><td><code>VALID_REAL_TO_STRING(Value: REAL)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>A REAL as text; an invalid number (e.g. NaN) gives 'NaN'.</td></tr>
<tr><td><code>VersionToByte(Value: VersionStruct)</code><br>→ <a href="Reference-ElementaryDataTypes">BYTE</a></td><td>Packs major and minor version into one byte of the telegram (the inverse of ByteToVersion).</td></tr>
<tr><td><code>WORD_TO_STRING_BIN(Value: WORD)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>A word as text of sixteen binary digits.</td></tr>
<tr><td><code>WORD_TO_STRING_HEX(Value: WORD)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>A word as hexadecimal text.</td></tr>
<tr><td><code>WordToArmConfigElbow(Value: WORD)</code><br>→ <a href="Enumerations-ArmConfigElbow">ArmConfigElbow</a></td><td>Reads the elbow configuration from a word of the telegram.</td></tr>
<tr><td><code>WordToArmConfigShoulder(Value: WORD)</code><br>→ <a href="Enumerations-ArmConfigShoulder">ArmConfigShoulder</a></td><td>Reads the shoulder configuration from a word of the telegram.</td></tr>
<tr><td><code>WordToArmConfigWrist(Value: WORD)</code><br>→ <a href="Enumerations-ArmConfigWrist">ArmConfigWrist</a></td><td>Reads the wrist configuration from a word of the telegram.</td></tr>
<tr><td><code>WORK_AREA_REACTION_MODE_TO_STRING(Value: WorkAreaReactionMode)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING</a></td><td>The value of <a href="Enumerations-WorkAreaReactionMode">WorkAreaReactionMode</a> as text, e.g. <code>NAME (0)</code>.</td></tr>
</table>

## String

<a id="string"></a>

<table>
<tr><th width="380">Function</th><th width="436">Description</th></tr>
<tr><td><code>StrPadRight(Str: STRING(255), SubStr: STRING(255), Length: INT)</code><br>→ <a href="Reference-ElementaryDataTypes">STRING(255)</a></td><td>Fills a string on the right with SubStr up to the total length Length.</td></tr>
<tr><td><code>StrReplace(Str: STRING(255), SubStr1: STRING(255), SubStr2: STRING(255))</code><br>→ <a href="Reference-ElementaryDataTypes">STRING(255)</a></td><td>Replaces every occurrence of SubStr1 in Str by SubStr2.</td></tr>
</table>

## Swap

<a id="swap"></a>

Change the byte order of a value. The library uses them when `RobotLibraryParameter.SWAP_BYTE_ORDER`
is TRUE.

<table>
<tr><th width="380">Function</th><th width="436">Description</th></tr>
<tr><td><code>GetHalfeByteHi(Value: BYTE)</code><br>→ <a href="Reference-ElementaryDataTypes">BYTE</a></td><td>Upper four bits (bits 4..7) of a byte, as a value 0..15.</td></tr>
<tr><td><code>GetHalfeByteLo(Value: BYTE)</code><br>→ <a href="Reference-ElementaryDataTypes">BYTE</a></td><td>Lower four bits (bits 0..3) of a byte, as a value 0..15.</td></tr>
<tr><td><code>SwapBytes(pValue: POINTER TO BYTE, Size: UDINT)</code></td><td>Reverses the byte order of a memory area in place (pointer and size in bytes).</td></tr>
<tr><td><code>SwapDword(Value: DWORD)</code><br>→ <a href="Reference-ElementaryDataTypes">DWORD</a></td><td>The <a href="Reference-ElementaryDataTypes">DWORD</a> value with its byte order reversed (telegram byte order).</td></tr>
<tr><td><code>SwapIecDate(Value: IEC_DATE)</code><br>→ <a href="Structures-IEC_DATE">IEC_DATE</a></td><td>The <a href="Structures-IEC_DATE">IEC_DATE</a> value with its byte order reversed (telegram byte order).</td></tr>
<tr><td><code>SwapIecTime(Value: TOD)</code><br>→ <a href="Reference-ElementaryDataTypes">TOD</a></td><td>The <a href="Reference-ElementaryDataTypes">TOD</a> value with its byte order reversed (telegram byte order).</td></tr>
<tr><td><code>SwapInt(Value: INT)</code><br>→ <a href="Reference-ElementaryDataTypes">INT</a></td><td>The <a href="Reference-ElementaryDataTypes">INT</a> value with its byte order reversed (telegram byte order).</td></tr>
<tr><td><code>SwapReal(Value: REAL)</code><br>→ <a href="Reference-ElementaryDataTypes">REAL</a></td><td>The <a href="Reference-ElementaryDataTypes">REAL</a> value with its byte order reversed (telegram byte order).</td></tr>
<tr><td><code>SwapUdint(Value: UDINT)</code><br>→ <a href="Reference-ElementaryDataTypes">UDINT</a></td><td>The <a href="Reference-ElementaryDataTypes">UDINT</a> value with its byte order reversed (telegram byte order).</td></tr>
<tr><td><code>SwapUint(Value: UINT)</code><br>→ <a href="Reference-ElementaryDataTypes">UINT</a></td><td>The <a href="Reference-ElementaryDataTypes">UINT</a> value with its byte order reversed (telegram byte order).</td></tr>
<tr><td><code>SwapWord(Value: UINT)</code><br>→ <a href="Reference-ElementaryDataTypes">WORD</a></td><td>The <a href="Reference-ElementaryDataTypes">UINT</a> value with its byte order reversed (telegram byte order).</td></tr>
</table>
