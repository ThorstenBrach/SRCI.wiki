# Error IDs

Every block reports a problem with `Error` = TRUE and a code in `ErrorID`; `ErrorIdEnum` carries the
same code as a value of [RobotLibraryErrorIdEnum](Enumerations-RobotLibraryErrorIdEnum), so a program or a watch window shows the
name. Warnings (`WarningID`, `16#7xxx`) and information (`InfoID`, `16#6xxx`) work the same way, but
the command did not fail. How the IDs, the message buffer and the acknowledgement work together is
explained in [Diagnostics](Concepts-Diagnostics).

This page lists all IDs of the library, grouped by where they come from, with a hint what to do.
*Client* means the library found the problem itself, usually before the command was sent; *Server*
means the robot controller refused or aborted the command. The tables are generated from the
library, so they always match the version you use.

## First aid

The errors that occur most often when a robot is put into operation:

| Code | Name | What to do |
|---|---|---|
| `16#8612` | `ERR_COMMANDS_NOT_ENABLED` | The RobotTask is not initialized yet. Check `RobotTask.Error`, the connection and the telegram length; start commands only when `RobotTask.Initialized` is TRUE. |
| `16#80A3` | `ERR_TELEGRAM_LENGTH_MISMATCH_0x80A3` | The telegram lengths of the RobotTask do not match the fieldbus modules of the robot (or the lengths of the TCP bridge). Use the same lengths on both sides. |
| `16#80A5` | `ERR_LIFESIGN_TIMEOUT_0x80A5` | The robot did not see a new LifeSign in time, or the other way round. Check the cycle time of the task and increase `ParCfg.Com.LifeSignTimeOut` (some robots pause their LifeSign for a few hundred ms after an error). |
| `16#8603` | `ERR_PROCESSINGMODE_NOT_ALLOWED` | The block does not support this `ProcessingMode`. See the parameter table of the block. |
| `16#8625` | `ERR_SEQFLAG_INVALID_IN_PROC_MODE` | `SequenceFlag` does not fit the `ProcessingMode`: parallel commands need `NO_SEQUENCE`, buffered commands a sequence. |
| `16#8C04` | `ERR_ROBOT_DISABLED_BY_ERROR` | An error is pending on the robot. Acknowledge it with [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB), then enable again. |
| `16#8C31` | `ERR_ENABLE_SWITCH_REQUIRED` | In T1/T2 the enabling switch must be pressed to switch the drives on. |
| `16#8C02` | `ERROR_CONTINUE_NOT_POSSIBLE_BY_NOT_IN_PRIMARY_POS` | The robot was moved away from its path (e.g. by jogging). Run [MC_ReturnToPrimaryFB](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB) before [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB). |
| `16#8E05` | `ERR_OPTIONAL_PARAM_BLENDING_MODE_NOT_SUPPORTED` | The robot does not support this blending mode. Choose another mode; the [robot vendor page](Introduction-RobotVendors) lists known limitations. |
| `16#8E09`, `16#8E10` | `ERR_OPTIONAL_PARAM_CONFIG_MODE_NOT_SUPPORTED`, `…TURN_MODE_NOT_SUPPORTED` | The robot does not support this `ConfigMode` / `TurnMode`. Set both explicitly; many robots accept only `FREE` or `SAME`. |
| `16#8D06` | `ERR_INVALID_PARAM_DECELERATION_RATE` | A rate is outside the range the robot accepts. Set the dynamics explicitly instead of leaving 0. |
| `5` | `ERR_FUNCTION_NOT_SUPPORTED` | The robot does not offer this function (`RCSupportedFunctions`). Check the [profile](Concepts-Profiles) of your robot. |
| `8` | `ERR_INVALID_PAR_CMD` | A parameter of `ParCmd` is out of range. The log of the library (log level *Error*) names the parameter. |

## Errors of the library

<a id="library"></a>

Found by the library itself: program faults, the parameter checks before a command is sent, and the
synchronization of tools, frames, loads and work areas between PLC and robot.

| &nbsp;Code&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Name and meaning&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | What to do |
|---|---|---|
| `1` | `ERR_INVALID_STEP`<br>Invalid step. | Internal state of a block is wrong. Reset the block (Execute/Enable FALSE) and start it again; if it repeats, note the block and report it. |
| `2` | `ERR_INVALID_LIBRARY_PARA`<br>Invalid library parameter. | A library parameter (`RobotLibraryParameter`, e.g. `TOOL_MAX`) has a value the library cannot use. Check the parameters of the library reference in the PLC project. |
| `3` | `ERR_INVALID_AXES_GROUP_ID`<br>Invalid axes groups ID. | `AxesGroupID` of the RobotTask is outside 0 … 15. Use 0 for one robot per connection. |
| `5` | `ERR_FUNCTION_NOT_SUPPORTED`<br>Function is not supported. | The robot does not report this function in `RCSupportedFunctions`. Check the [profile](Concepts-Profiles) of your robot and its vendor page; use another block or ask the vendor. |
| `6` | `ERR_TIMEOUT_CMD`<br>Timeout during command execution. | The robot did not answer the command in time (5 s). Check the connection and the message log; a robot that is busy or in an error state may not take new commands. |
| `7` | `ERR_INVALID_PAR_CMD_SYNC_REACTION`<br>Invalid command parameter SyncReaction. | `SyncReaction` of the RobotTask has an undefined value. Use one of the values of [SyncReaction](Enumerations-SyncReaction). |
| `8` | `ERR_INVALID_PAR_CMD`<br>Invalid command parameter - see log file for details (LogLevel Error). | A value in `ParCmd` is outside its range. `ErrorAddTxt` and the library log (level *Error*) name the parameter; the range is in the parameter table of the block. |
| `9` | `ERR_SYNC_STATE_PROHIBITS_COMMAND`<br>Synchronisation state prohibits command execution. | The user data are not synchronized and `SyncReaction` does not allow this command now. Wait for `Synchronized`, or fix the synchronization (see [RobotTask](Concepts-RobotTask#synchronization-of-data)). |
| `11` | `ERR_LOADNO_UNAVAILABLE`<br>*Client:* Invalid parameter value - LoadNo not available on RC.<br>*blocks with "LoadNo"* | This `LoadNo` does not exist on the robot. Use a load that exists, or write it first with [MC_WriteLoadDataFB](FunctionBlocks-Write-MC_WriteLoadDataFB). |
| `12` | `ERR_WORKAREANO_RANGE`<br>*Client:* Invalid parameter value - WorkAreaNo outside of the allowed range -1..254.<br>*blocks with "WorkAreaNo"* | `WorkAreaNo` is outside -1 … 254. |
| `13` | `ERR_WORKAREANO_UNAVAILABLE`<br>*Client:* Invalid parameter value - LoadNo not available on RC.<br>*blocks with "LoadNo"* | This work area does not exist on the robot. Write it first with [MC_WriteWorkAreaFB](FunctionBlocks-WorkAreas-MC_WriteWorkAreaFB). |
| `14` | `ERR_TRIGGERMODE_NOT_ALLOWED`<br>*Client:* Specified TriggerMode not allowed.<br>*blocks with "TriggerMode"* | The block does not accept this `TriggerMode`. See its parameter table. |
| `15` | `ERR_FRAMECALCULATIONMODE_INVALID`<br>*Client:* Specified Frame calculation mode not valid.<br>*blocks with "FrameCalculationMode"* | Undefined `FrameCalculationMode`. Use a value of the enumeration. |
| `16` | `ERR_SYNC_TOOL_COUNT_RC_HIGHER_THAN_PLC`<br>RC tool count higher than PLC tool count -&gt; Synchronization not possible. | The robot has more tools than the PLC array can hold. Increase `TOOL_MAX` of the library (or the Python array) to at least the highest tool index of the robot + 1. |
| `17` | `ERR_SYNC_LOAD_COUNT_RC_HIGHER_THAN_PLC`<br>RC load count higher than PLC load count -&gt; Synchronization not possible. | The robot has more loads than the PLC array can hold. Increase `LOAD_MAX`. |
| `18` | `ERR_SYNC_FRAME_COUNT_RC_HIGHER_THAN_PLC`<br>RC frame count higher than PLC frame count -&gt; Synchronization not possible. | The robot has more frames than the PLC array can hold. Increase `FRAME_MAX`. |
| `19` | `ERR_SYNC_WORKAREA_COUNT_RC_HIGHER_THAN_PLC`<br>RC workarea count higher than PLC workarea count -&gt; Synchronization not possible. | The robot has more work areas than the PLC array can hold. Increase `WORK_AREAS_MAX`. |
| `16#A1` | `ERR_TELEGRAM_CONTROL_MISMATCH_TELEGRAM_STATE_0xA1`<br>Telegram control does not match the telegram state. | The interface lost its initialization (e.g. the robot was restarted). Reset `Enable` of the RobotTask and set it again; the message log may tell the reason. |
| `16#A2` | `ERR_INIT_LOST_UNKNOWN_0xA2`<br>Initialization lost for unknown reason. See message log after reinitializing. | The interface lost its initialization (e.g. the robot was restarted). Reset `Enable` of the RobotTask and set it again; the message log may tell the reason. |
| `16#A3` | `ERR_TELEGRAM_LENGTH_MISMATCH_0xA3`<br>Telegram length does not match the length provided in the communication interface. | The telegram lengths of PLC and robot differ. Use the same input and output lengths on both sides (fieldbus modules or bridge). |
| `16#A4` | `ERR_SRCI_MAJOR_VERSION_INCOMPATIBLE_0xA4`<br>Incompatible major SRCI version. | The robot speaks another SRCI major version than the library. Update the robot interpreter or use a matching library. |
| `16#A5` | `ERR_LIFESIGN_TIMEOUT_0xA5`<br>Lifesign timeout. | No new LifeSign in time. Check the cycle time of the PLC task and increase `LifeSignTimeOut` (some robots pause it after an error); check the fieldbus. |
| `16#A6` | `ERR_CYCLIC_DATA_TOO_LARGE_0xA6`<br>The selected optional cyclic data does not fit in the given telegram size. | The selected optional cyclic data do not fit into the telegram. Select fewer of them or use a longer telegram. |
| `16#A7` | `ERR_INTERFACE_WAS_RESET_AFTER_INIT_0xA7`<br>The robot interface was reset after being initialized. | The interface lost its initialization (e.g. the robot was restarted). Reset `Enable` of the RobotTask and set it again; the message log may tell the reason. |
| `16#A8` | `ERR_TELEGRAM_SEQ_TIMEOUT_0xA8`<br>Telegram sequence timeout. | A multi-part telegram was not completed in time. Check the cycle time and the fieldbus. |
| `16#A9` | `ERR_TELEGRAM_NO_CHANGED_AFTER_INIT_0xA9`<br>The telegram number changed after initialization. | The telegram configuration (number, two sequences) is invalid or not supported by the other side. Configure both sides the same way and reinitialize. |
| `16#AA` | `ERR_AXESGROUP_ID_INVALID_0xAA`<br>Invalid AxesGroupID. | `AxesGroupID` is not valid (0 … 15) or unknown to the robot. |
| `16#AB` | `ERR_TELEGRAM_NUMBER_INVALID_0xAB`<br>Telegram number is invalid. E.g. TwoSequences is only activated in one direction. | The telegram configuration (number, two sequences) is invalid or not supported by the other side. Configure both sides the same way and reinitialize. |
| `16#AC` | `ERR_TELEGRAM_NUMBER_NOT_SUPPORTED_0xAC`<br>Telegram Number is not supported. | The telegram configuration (number, two sequences) is invalid or not supported by the other side. Configure both sides the same way and reinitialize. |
| `16#AD` | `ERR_SERVER_CONNECTION_LOST_0xAD`<br>*Server:* Connection to the communication partner was lost. | The robot lost the connection to the PLC. Check the fieldbus, then reinitialize the RobotTask. |

## Communication and initialization

<a id="communication"></a>

Problems of the cyclic telegram exchange: connection, telegram length, LifeSign, telegram sequence
and version. They are reported by the RobotTask and stop all commands. When the cause is removed,
connect again with a new rising edge of `Enable` of the RobotTask (see [RobotTask and
initialization](Concepts-RobotTask#when-the-connection-is-lost)). Codes `16#A1` … `16#AD` in the table above have the same
meaning as `16#80A1` … `16#80AD`.

| &nbsp;&nbsp;&nbsp;Code&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Name and meaning&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | What to do |
|---|---|---|
| `16#8001` | `ERR_WRONG_TELEGRAM_STATE`<br>*Client:* Wrong Telegram State (Two Sequences not in both directions active). | Two sequences are not active in both directions. Configure the telegram the same way on PLC and robot. |
| `16#8002` | `ERR_ACYCLIC_AREA_TO_SMALL_PLC_TO_ROB`<br>*Client:* Acyclic area client to server too small. | The telegram is too short for the commands (PLC to robot). Use a longer telegram on both sides. |
| `16#8003` | `ERR_ACYCLIC_AREA_TO_SMALL_ROB_TO_PLC`<br>*Client:* Acyclic area server to client too small. | The telegram is too short for the responses (robot to PLC). Use a longer telegram on both sides. |
| `16#8004` | `ERR_LIFESIGN_TIMEOUT_0x8004`<br>Lifesign timeout. | No new LifeSign in time. Check the cycle time of the PLC task and increase `LifeSignTimeOut` (some robots pause it after an error); check the fieldbus. |
| `16#8004` | `ERR_LIFESIGN_TIMEOUT_0x8005`<br>*Client:* Lifesign timeout. | No new LifeSign in time. Check the cycle time of the PLC task and increase `LifeSignTimeOut` (some robots pause it after an error); check the fieldbus. |
| `16#8005` | `ERR_TELEGRAM_SEQ_TIMEOUT_0x8005`<br>*Client:* Telegram sequence timeout. | A multi-part telegram was not completed in time. Check the cycle time and the fieldbus. |
| `16#8007` | `ERR_AXESGROUP_INVALID`<br>*Client:* Assigned AxesGroup not valid. | A second RobotTask uses the same `AxesGroup`. Use one RobotTask per axes group. |
| `16#8008` | `ERR_PERIPHERY_INVALID`<br>*Client:* Assigned periphery not valid. | A second RobotTask uses the same telegram buffers. Give each RobotTask its own buffers. |
| `16#8009` | `ERR_INVALID_ROBOT_STATE`<br>*Client:* Invalid state of the robot (more than 1 CMD active). | The robot reports more than one active command where only one is possible. Reset the robot (GroupReset) and check the message log. |
| `16#8013` | `ERR_TELEGRAM_NUMBER_CHANGED_AFTER_INIT`<br>*Client:* Telegram Number changed after initialization. Reinitialize by disabling and enabling the RobotTask. | The telegram configuration was changed while connected. Reset `Enable` of the RobotTask and set it again. |
| `16#80A1` | `ERR_TELEGRAM_CONTROL_MISMATCH_TELEGRAM_STATE_0x80A1`<br>*Client:* Telegram control does not match the telegram state. | The interface lost its initialization (e.g. the robot was restarted). Reset `Enable` of the RobotTask and set it again; the message log may tell the reason. |
| `16#80A2` | `ERR_INIT_LOST_UNKNOWN_0x80A2`<br>*Client:* Initialization lost for unknown reason. See message log after reinitializing. | The interface lost its initialization (e.g. the robot was restarted). Reset `Enable` of the RobotTask and set it again; the message log may tell the reason. |
| `16#80A3` | `ERR_TELEGRAM_LENGTH_MISMATCH_0x80A3`<br>*Client:* Telegram length does not match the length provided in the communication interface, or the communication interface is too small. | The telegram lengths of PLC and robot differ. Use the same input and output lengths on both sides (fieldbus modules or bridge). |
| `16#80A4` | `ERR_SRCI_MAJOR_VERSION_INCOMPATIBLE_0x80A4`<br>*Client:* Incompatible major SRCI version. | The robot speaks another SRCI major version than the library. Update the robot interpreter or use a matching library. |
| `16#80A5` | `ERR_LIFESIGN_TIMEOUT_0x80A5`<br>*Client:* Lifesign timeout. | No new LifeSign in time. Check the cycle time of the PLC task and increase `LifeSignTimeOut` (some robots pause it after an error); check the fieldbus. |
| `16#80A6` | `ERR_CYCLIC_DATA_TOO_LARGE_0x80A6`<br>*Client:* The selected optional cyclic data does not fit in the given telegram size. | The selected optional cyclic data do not fit into the telegram. Select fewer of them or use a longer telegram. |
| `16#80A7` | `ERR_INTERFACE_WAS_RESET_AFTER_INIT_0x80A7`<br>*Client:* The robot interface was reset after being initialized. | The interface lost its initialization (e.g. the robot was restarted). Reset `Enable` of the RobotTask and set it again; the message log may tell the reason. |
| `16#80A8` | `ERR_TELEGRAM_SEQ_TIMEOUT_0x80A8`<br>Telegram seq timeout. | A multi-part telegram was not completed in time. Check the cycle time and the fieldbus. |
| `16#80A8` | `ERR_TELEGRAM_SEQ_TIMEOUT_0x80A8_0x80A8`<br>*Client:* Telegram sequence timeout. | A multi-part telegram was not completed in time. Check the cycle time and the fieldbus. |
| `16#80A9` | `ERR_TELEGRAM_NO_CHANGED_AFTER_INIT_0x80A9`<br>*Client:* The telegram number changed after initialization. | The telegram configuration (number, two sequences) is invalid or not supported by the other side. Configure both sides the same way and reinitialize. |
| `16#80AA` | `ERR_AXESGROUP_ID_INVALID_0x80AA`<br>*Client:* Error: Invalid AxesGroupID. | `AxesGroupID` is not valid (0 … 15) or unknown to the robot. |
| `16#80AB` | `ERR_TELEGRAM_NUMBER_INVALID_0x80AB`<br>*Client:* Telegram number is invalid. E.g. TwoSequences is only activated in one direction. | The telegram configuration (number, two sequences) is invalid or not supported by the other side. Configure both sides the same way and reinitialize. |
| `16#80AC` | `ERR_TELEGRAM_NUMBER_NOT_SUPPORTED_0x80AC`<br>*Client:* Telegram Number is not supported. | The telegram configuration (number, two sequences) is invalid or not supported by the other side. Configure both sides the same way and reinitialize. |
| `16#8A01` | `ERR_ACR_REGISER_IS_FULL`<br>*Server:* The ACR is full. RA is disabled. | The command register of the robot is full and the robot was disabled. Send fewer commands at once (reset finished blocks), then GroupReset and enable. |
| `16#8A02` | `ERR_MANDATORY_CMD_STOPPED`<br>*Server:* The execution of a mandatory command has been stopped. Exchange config must run for the system to run. | A mandatory command (e.g. ExchangeConfiguration) was stopped. Restart the RobotTask. |
| `16#8A03` | `ERR_INCONSISTENT_DATA_RECEIVED`<br>*Server:* Inconsistent data received. Make sure the complete telegram data is sent to RC in one frame. | The robot received a telegram that was not consistent. Copy the whole telegram in one task cycle, consistently for the fieldbus. |
| `16#8AAD` | `ERR_CONNECTION_LOST`<br>*Client:* Connection to the communication partner was lost. | The connection to the robot is lost. Check cable, fieldbus and the robot, then reset `Enable` of the RobotTask and set it again. |
| `16#9001` | `ERR_FATAL_ERROR_REINIT_REQUIRED`<br>*Client:* Fatal Error occurred. Reinitialization of Robot_Task is required. | Fatal error of the interface. Reset `Enable` of the RobotTask and set it again. |

## Parameter checks of the library

<a id="parameters"></a>

The library checks the parameters of a command before it sends it. The robot never sees such a
command; correct the parameter named in the message and start the block again.

| &nbsp;&nbsp;&nbsp;Code&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Name and meaning&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | What to do |
|---|---|---|
| `16#8401` | `ERR_VELOCITY_INVALID`<br>*Client:* Specified Velocity not valid.<br>*blocks with "Velocity"* | The value is outside the range the library accepts (see the parameter table). A negative rate means "use the default". |
| `16#8402` | `ERR_ACCELERATION_INVALID`<br>*Client:* Specified Acceleration not valid.<br>*blocks with "Acceleration"* | The value is outside the range the library accepts (see the parameter table). A negative rate means "use the default". |
| `16#8403` | `ERR_DECELERATION_INVALID`<br>*Client:* Specified Deceleration not valid.<br>*blocks with "Deceleration"* | The value is outside the range the library accepts (see the parameter table). A negative rate means "use the default". |
| `16#8404` | `ERR_JERK_INVALID`<br>*Client:* Specified Jerk not valid.<br>*blocks with "Jerk"* | The value is outside the range the library accepts (see the parameter table). A negative rate means "use the default". |
| `16#8405` | `ERR_CONFIGMODE_ELBOW_INVALID`<br>*Client:* Invalid parameter value - ConfigMode Elbow.<br>*blocks with "ConfigMode"* | `ConfigMode` has an undefined value. Use a value of [ArmConfigParameter](Structures-ArmConfigParameter); `FREE` lets the robot choose. |
| `16#8406` | `ERR_CONFIGMODE_SHOULDER_INVALID`<br>*Client:* Invalid parameter value - ConfigMode Shoulder.<br>*blocks with "ConfigMode"* | `ConfigMode` has an undefined value. Use a value of [ArmConfigParameter](Structures-ArmConfigParameter); `FREE` lets the robot choose. |
| `16#8407` | `ERR_CONFIGMODE_WRIST_INVALID`<br>*Client:* Invalid parameter value - ConfigMode Wrist.<br>*blocks with "ConfigMode"* | `ConfigMode` has an undefined value. Use a value of [ArmConfigParameter](Structures-ArmConfigParameter); `FREE` lets the robot choose. |
| `16#8409` | `ERR_TRAJECTORYMODE_INVALID`<br>*Client:* Invalid parameter value - TrajectoryMode.<br>*blocks with "TrajectoryMode"* | The value is outside the range the library accepts; see the parameter table of the block. |
| `16#8410` | `ERR_OVERRIDE_INVALID`<br>*Client:* Invalid parameter value - Override.<br>*blocks with "Override"* | The value is outside the range the library accepts; see the parameter table of the block. |
| `16#8411` | `ERR_ABORTINGMODE_INVALID`<br>*Client:* Invalid parameter value - AbortingMode. Only 0: Buffer / 1: Abort are valid.<br>*blocks with "AbortingMode"* | The value is outside the range the library accepts; see the parameter table of the block. |
| `16#8412` | `ERR_TOOLNO_RANGE`<br>*Client:* Invalid parameter value - ToolNo outside of the allowed range -1..254.<br>*blocks with "ToolNo"* | The number is outside -1 … 254. Use 0 for flange / world, 1 … 254 for defined data. |
| `16#8413` | `ERR_TOOLNO_UNAVAILABLE`<br>*Client:* Invalid parameter value - ToolNo not available on RC.<br>*blocks with "ToolNo"* | This number does not exist on the robot (and not in the PLC data). Define it first or use an existing one. |
| `16#8414` | `ERR_FRAMENO_RANGE`<br>*Client:* Invalid parameter value - FrameNo outside of the allowed range -1..254.<br>*blocks with "FrameNo"* | The number is outside -1 … 254. Use 0 for flange / world, 1 … 254 for defined data. |
| `16#8415` | `ERR_FRAMENO_UNAVAILABLE`<br>*Client:* Invalid parameter value - FrameNo not available on RC.<br>*blocks with "FrameNo"* | This number does not exist on the robot (and not in the PLC data). Define it first or use an existing one. |
| `16#8416` | `ERR_ACYCLICDATA_TOO_LARGE`<br>*Client:* The array specified for AcyclicData exceeds the supported maximum length of 190 bytes.<br>*"CallSubprogram"* | More than 190 bytes `AcyclicData` for CallSubprogram. Send less data per call. |
| `16#8417` | `ERR_RETURNACYCLICDATA_TRUNCATED`<br>*Client:* The array length specified for ReturnAcyclicData is not sufficient for the returned data. The data has been truncated.<br>*"CallSubprogram"* | The array for the returned data is too short; the data were cut. Use a longer `ReturnAcyclicData` array. |
| `16#8418` | `ERR_LOADNO_RANGE`<br>*Client:* Invalid parameter value - LoadNo outside of the allowed range -1..254.<br>*all blocks* | The number is outside -1 … 254. Use 0 for flange / world, 1 … 254 for defined data. |
| `16#8419` | `ERR_EXPORTMODE_NOT_EXIST`<br>Invalid parameter value - the requested ExportMode does not exist. | This `ExportMode` does not exist. Use 0 (output of the block). |
| `16#8420` | `ERR_EXPORTNAME_NOT_EXIST`<br>Invalid parameter value - the requested ExportName does not exist. | The export name is unknown on the robot. |
| `16#8421` | `ERR_EXPORTNAME_ALREADY_EXISTS`<br>The given ExportName is already exist. | An export with this name exists already. Use another name. |
| `16#8422` | `ERR_DATALOG_NO_MEMORY_LEFT`<br>No memory is left for data log. | The robot has no memory left for the log. Delete old logs on the robot. |
| `16#8425` | `ERR_DATALOG_ERROR_OCCURRED`<br>An Error occurred during data loging . Message encludes Error ID. | Logging failed on the robot. The message log tells why. |

## Processing mode, sequences and triggers

<a id="processing"></a>

The combination of `ProcessingMode`, `SequenceFlag`, `EmitterID` and `ListenerID` does not fit, or
the block was used while the interface was not ready. See [Function block
behavior](Concepts-FunctionBlockBehavior), [Sequences](Concepts-Sequences) and
[Triggers](Concepts-Triggers).

| &nbsp;&nbsp;&nbsp;Code&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Name and meaning&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | What to do |
|---|---|---|
| `16#8601` | `ERR_INTERNAL_UNDEFINED_STEP`<br>Internal System Error "Undefined Step". | Internal error of the library. Reset the block and report the case with the message log. |
| `16#8602` | `ERR_PROCESSINGMODE_NOT_DEFINED`<br>*Client:* Specified ProcessingMode not defined.<br>*blocks with "ProcessingMode"* | `ProcessingMode` has an undefined value. Use a value of [ProcessingMode](Enumerations-ProcessingMode). |
| `16#8603` | `ERR_PROCESSINGMODE_NOT_ALLOWED`<br>*Client:* Specified ProcessingMode not allowed.<br>*blocks with "ProcessingMode"* | The block does not support this `ProcessingMode`. The parameter table of the block lists the allowed modes. |
| `16#8604` | `ERR_EMITTERID_NOT_ALLOWED`<br>*Client:* Specified Emitter ID not allowed.<br>*blocks with "EmitterID"* | This block cannot emit a trigger, or the `EmitterID` is outside its range. See [Triggers](Concepts-Triggers). |
| `16#8605` | `ERR_LISTENERID_NOT_ALLOWED`<br>*Client:* Specified Listener ID not allowed.<br>*blocks with "ListenerID"* | `ListenerID` &gt; 0 needs a trigger based `ProcessingMode` (trigger once / multiple). |
| `16#8609` | `ERR_PROCSEQFLAG_CHANGED`<br>*Client:* ProcessingMode or SequenceFlag changed during execution.<br>*blocks with "ProcessingMode" or "SequenceFlag"* | `ProcessingMode` or `SequenceFlag` was changed while the command runs. Change them only while the block is idle. |
| `16#8610` | `ERR_PRIORITY_TOO_LOW`<br>Specified priority to high. | The priority of the command is out of range. Use the default. |
| `16#8611` | `ERR_PRIORITY_TOO_HIGH`<br>Specified priority to low. | The priority of the command is out of range. Use the default. |
| `16#8612` | `ERR_COMMANDS_NOT_ENABLED`<br>*Client:* Commands are not Enabled (First Robot must be initialized).<br>*all blocks* | The RobotTask is not initialized (yet). Start commands only when `RobotTask.Initialized` is TRUE; if it does not become TRUE, check `RobotTask.Error`, the connection and the telegram length. |
| `16#8613` | `ERR_ROBOT_ERROR_NO_ID`<br>*Client:* Error received from robot without error ID.<br>*all blocks* | The robot reported an error without a code. Read the message log (`AxesGroup.MessageLog`) for the text. |
| `16#8614` | `ERR_AXESGROUP_CHANGED`<br>*Client:* AxesGroup changed during execution.<br>*all blocks* | The `AxesGroup` input of the block was changed while it was busy. Connect a block to one axes group only. |
| `16#8615` | `ERR_INTERNAL_ERROR_WITHOUT_ID`<br>Internal System Error "Error without Error ID. | Internal error without code. Reset the block; report it with the message log if it repeats. |
| `16#8616` | `ERR_SEQFLAG_NOT_ALLOWED`<br>*Client:* Specified SEQ Flag not allowed.<br>*blocks with "SequenceFlag"* | The block does not allow this `SequenceFlag`. See its parameter table and [Sequences](Concepts-Sequences). |
| `16#8617` | `ERR_AXESGROUP_CLEARED`<br>*Client:* AxesGroup cleared during execution.<br>*all blocks* | The axes group was reset while the command was running (connection lost or RobotTask restarted). Start the command again when the RobotTask is initialized. |
| `16#8618` | `ERR_NO_FREE_ACR_ENTRY`<br>*Client:* No free ACR entry available.<br>*all blocks* | All entries of the command register are in use: too many commands at the same time. Wait for running commands to end, reset blocks that are done, deactivate continuous and trigger commands you no longer need, or increase the library parameter `ACTIVE_CMD_REGISTER_ENTRIES_MAX`. |
| `16#8625` | `ERR_SEQFLAG_INVALID_IN_PROC_MODE`<br>*Client:* Sequence flag must be 0 in the selected ProcessingMode.<br>*blocks with "ProcessingMode" or "SequenceFlag"* | `SequenceFlag` does not fit the `ProcessingMode`: parallel and continuous commands need `NO_SEQUENCE`, buffered commands a sequence. |
| `16#8626` | `ERR_LISTENERID_MUST_BE_GREATER_THAN_ZERO`<br>*Client:* Specified Listener ID must be &gt; 0 for selected trigger based ProcessingMode.<br>*blocks with "ListenerID"* | A trigger based `ProcessingMode` needs `ListenerID` &gt; 0 (the `EmitterID` of the trigger). |
| `16#8627` | `ERR_EMITTERID_MUST_BE_ZERO`<br>*Client:* Specified Emitter ID must be 0.<br>*blocks with "EmitterID"* | This block cannot emit a trigger here; set `EmitterID` to 0. |
| `16#8635` | `ERR_LISTENERID_MUST_BE_POSITIVE`<br>*Client:* Specified Listener ID must be a positive value (&gt;= 0).<br>*blocks with "ListenerID"* | `ListenerID` must not be negative. |

## State of the robot

<a id="state"></a>

The robot controller refused the command because of its current state: drives off, an error
pending, the wrong operation mode, the robot off its path, a position it cannot reach. Bring the
robot into the required state and repeat the command.

| &nbsp;&nbsp;&nbsp;Code&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Name and meaning&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | What to do |
|---|---|---|
| `16#8C01` | `ERROR_CONTINUE_NOT_POSSIBLE_BY_NOT_ENABLED`<br>*Server:* Continue not possible - robot is not enabled.<br>*"GroupContinue"* | Switch the drives on with [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB) first, then continue. |
| `16#8C02` | `ERROR_CONTINUE_NOT_POSSIBLE_BY_NOT_IN_PRIMARY_POS`<br>*Server:* Continue not possible - robot is not inPrimaryPosition.<br>*"GroupContinue"* | The robot was moved away from its path (e.g. by jogging). Run [MC_ReturnToPrimaryFB](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB) first, then [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB). |
| `16#8C03` | `ERR_ROBOT_DISABLED`<br>*Server:* Robot disabled.<br>*"EnableRobot"* | The drives are off. Enable the robot with [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB). |
| `16#8C04` | `ERR_ROBOT_DISABLED_BY_ERROR`<br>*Server:* Robot disabled due to an error.<br>*"EnableRobot"* | An error is pending on the robot. Acknowledge it with [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB), then enable again. |
| `16#8C05` | `ERR_MANDATORY_CMDS_MISSING`<br>*Server:* Not all mandatory commands have been called yet.<br>*"EnableRobot"* | The robot expects the mandatory commands of the start-up first. Wait until the RobotTask is `Initialized`. |
| `16#8C06` | `ERR_RI_NOT_SYNCHRONIZED`<br>*Server:* RI state is NOT_SYNCHRONIZED and the respective syncReaction denies enabling in this state.<br>*"EnableRobot"* | The user data are not synchronized and `SyncReaction` forbids enabling. Fix the synchronization or choose another `SyncReaction`. |
| `16#8C07` | `ERR_LIMIT_EXCEEDED_RETURN_POS`<br>*Server:* Limit exceeded. Move closer to return position.<br>*"ReturnToPrimary"* | The robot is farther from its path than `DistanceLimit` allows. Jog it closer, or increase `DistanceLimit` with care. |
| `16#8C08` | `ERR_SET_OPMODE_T1EXT_REQUIRED`<br>*Server:* Invalid parameter value - Must switch to T1Ext when changing between AutoExt and T2Ext.<br>*"SetOperationMode"* | Between *Automatic External* and *T2 External* the robot must pass *T1 External*. Switch to T1 External first. |
| `16#8C09` | `ERR_WRITE_DYNAMIC_FRAME`<br>*Server:* Cannot write to a dynamic frame (frame used by e.g. conveyor tracking).<br>*"WriteFrameData"* | The frame is a dynamic frame (e.g. of conveyor tracking) and cannot be written. Use another frame number. |
| `16#8C10` | `ERR_CONTINUE_NOT_POSSIBLE_BY_MANUAL_MODE`<br>*Server:* Continue not possible in manual operation mode.<br>*"GroupContinue"* | This robot does not continue in a manual mode. Restart the motion, or continue in automatic mode. |
| `16#8C12` | `ERR_FRAME_REFERENCING_INVALID`<br>*Server:* It is not allowed to reference a frame which already references another frame.<br>*"WriteFrame"* | A frame may only reference a frame that has no reference itself. Change `ReferenceFrame`. |
| `16#8C13` | `ERR_FRAME_INVALID`<br>*Server:* The referenced Frame is invalid, dynamic (frame used by e.g. conveyor tracking) or does not exist.<br>*"WriteFrame"* | The referenced frame does not exist or is dynamic. Check `ReferenceFrame`. |
| `16#8C14` | `ERR_TOOLID_DIFFERS_TARGET`<br>*Server:* Currently used tool ID differs from the tool ID of the target position.<br>*"ReturnToPrimary"* | The robot uses another tool than at the interrupted point. Select the tool of `OutCmd.PrimaryPosToolNo` and return again. |
| `16#8C15` | `ERR_WRITE_FRAME_DURING_MOVE`<br>*Server:* Writing a Frame during an active movement is not supported by this RC.<br>*"WriteFrame"* | This robot cannot write a frame while it moves. Write it while the robot stands still. |
| `16#8C16` | `ERR_WRITE_TOOL_DURING_MOVE`<br>*Server:* Writing a Tool during an active movement is not supported by this RC.<br>*"WriteToolData"* | This robot cannot write a tool while it moves. Write it while the robot stands still. |
| `16#8C17` | `ERR_WRITE_LOAD_DURING_MOVE`<br>*Server:* Writing a Load during an active movement is not supported by this RC.<br>*"WriteLoadData"* | This robot cannot write a load while it moves. Write it while the robot stands still. |
| `16#8C20` | `ERR_MANUAL_STEP_NOT_ALLOWED`<br>*Server:* ManualStep is not allowed in Automatic External.<br>*"EnableRobot"* | `ManualStep` is only for the manual modes. Do not set it in Automatic External. |
| `16#8C21` | `ERR_MANUAL_STEP_ONLY_IN_STEP_MODE_ALLOWED`<br>*Server:* ManualStep is only allowed when StepMode is active.<br>*"EnableRobot"* | Activate a `StepMode` before using `ManualStep`. |
| `16#8C22` | `ERR_TOOLDATA_DIFFERS`<br>*Server:* The current ToolData has changed and differs from the one when the primary position was left. Returning is not possible.<br>*"ReturnToPrimary"* | The tool data were changed after the robot left its path; returning could end at another place. Restore the data, or use `AllowDifferences` if you are sure. |
| `16#8C23` | `ERR_LOADDATA_DIFFERS`<br>*Server:* The current LoadData has changed and differs from the one when the primary position was left. Returning is not possible.<br>*"ReturnToPrimary"* | The load data were changed after the robot left its path. Restore them, or use `AllowDifferences` if you are sure. |
| `16#8C24` | `ERR_FRAMEDATA_DIFFERS`<br>*Server:* The current FrameData has changed and differs from the one when the primary position was left. Returning is not possible.<br>*"ReturnToPrimary"* | The frame data were changed after the robot left its path. Restore them, or use `AllowDifferences` if you are sure. |
| `16#8C25` | `ERR_REF_FRAMEDATA_CHANGED`<br>*Server:* The current reference FrameData has changed and differs from the one when the primary position was left. Returning is not possible.<br>*"ReturnToPrimary"* | A reference frame was changed after the robot left its path. Restore it, or use `AllowDifferences` if you are sure. |
| `16#8C26` | `ERR_TOOLNO_DIFFERS_TARGET`<br>*Server:* The ToolNo differs from the one in the return position. Returning is not possible.<br>*"ReturnToPrimary"* | Use the `ToolNo` of the interrupted motion (`OutCmd.PrimaryPosToolNo`). |
| `16#8C27` | `ERR_FRAMENO_DIFFERS_TARGET`<br>*Server:* The FrameNo differs from the one in the return position. Returning is not possible.<br>*"ReturnToPrimary"* | Use the `FrameNo` of the interrupted motion (`OutCmd.PrimaryPosFrameNo`). |
| `16#8C28` | `ERR_CONTINUE_WHILE_STOPPING`<br>*Server:* Continue is not possible while the Robot is interrupting or stopping.<br>*"GroupContinue"* | The robot is still stopping. Wait until it stands, then continue. |
| `16#8C29` | `ERR_SOFTWARE_LIMITS_FOR_NON_EXISTING_AXIS`<br>*Server:* Software limits could not be set because values were specified for non-existing axes.<br>*"WriteSWLimits"* | Limits were given for axes the robot does not have. Leave them at 0 for missing axes. |
| `16#8C30` | `ERR_RI_NOT_SYNCHRONIZED_CONTINUE_DENIED`<br>*Server:* RI state is NOT_SYNCHRONIZED and the respective syncReaction denies continue in this state.<br>*"GroupContinue"* | The user data are not synchronized and `SyncReaction` forbids continuing. Fix the synchronization first. |
| `16#8C31` | `ERR_ENABLE_SWITCH_REQUIRED`<br>*Server:* Enable switch must be active to enable the robot.<br>*"EnableRobot"* | In T1/T2 press the enabling switch of the teach pendant to switch the drives on. |
| `16#8C32` | `ERR_MANUAL_STEP_WHILE_DISABLED`<br>*Server:* Manual step sent while robot not enabled.<br>*"EnableRobot"* | Enable the robot before you send `ManualStep`. |
| `16#8C33` | `ERR_JOG_NOT_ALLOWED_DURING_MOVE`<br>*Server:* Jog not possible during active movement.<br>*"GroupJog"* | Interrupt or stop the motion first (GroupInterrupt / GroupStop), then jog. |
| `16#8C34` | `ERR_TARGET_POS_FOR_NON_EXISTING_AXIS`<br>*Server:* Target position was commanded for an external axis which does not exist.<br>*All move commands* | The target has a value for an axis the robot does not have. Leave unused axes at 0. |
| `16#8C35` | `ERR_JOG_AXIS_NOT_EXIST`<br>*Server:* Jog of axis is not possible. Axis does not exist.<br>*"GroupJog"* | This axis does not exist on the robot. Jog another axis. |
| `16#8C36` | `ERR_INC_JOG_ONE_AXIS_ONLY`<br>*Server:* Incremental jog is only possible in one axis of rotation.<br>*"GroupJog"* | Incremental jogging works for one direction at a time. Press one direction only. |
| `16#8C37` | `ERR_JOBID_NOT_EXIST`<br>*Server:* A program for the supplied JobID does not exist.<br>*"CallSubprogram", "StopSubprogram"* | No program with this `JobID` exists on the robot. Check the program number in the robot. |
| `16#8C38` | `ERR_ONLY_ALLOWED_IN_SEQ_BUFFER`<br>*Server:* A program including motion commands is only allowed to be executed in a sequence buffer.<br>*"CallSubprogram"* | A program that moves the robot must run in a sequence: use a buffered `ProcessingMode` with a `SequenceFlag`. |
| `16#8C39` | `ERR_JOB_ALREADY_RUNNING`<br>*Server:* A program with the same number is already running. Multiple instances are not supported.<br>*"CallSubprogram"* | This program is already running; the robot runs one instance only. Wait for the end or stop it. |
| `16#8C42` | `ERR_JOBID_CHANGE_PM3_NOT_ALLOWED`<br>*Server:* Changing the JobID in PM 3 during runtime of this CMD is not supported.<br>*"CallSubprogram"* | The `JobID` cannot be changed while the program runs continuously. Stop it first. |
| `16#8C43` | `ERR_CONTINUE_DURING_STOPPING`<br>*Server:* Continue is not possible while the robot is stopping due to GroupInterrupt, GroupStop, SetSequence, or GroupJog.<br>*"GroupContinue"* | The robot is still stopping (GroupInterrupt, GroupStop, SetSequence or GroupJog). Wait until it stands. |
| `16#8C52` | `ERR_JOG_STOPPED_BY_ENABLE_RELEASED`<br>*Server:* GroupJog motion was stopped due to the release of the enable switch.<br>*"GroupJog"* | The enabling switch was released during jogging. Press it again and jog. |
| `16#8C53` | `ERR_SWLIMITS_NOT_ALLOWED_ROBOT_IS_OUTSIDE`<br>*Server:* Setting the limits is not possible because the current robot position is currently outside of those limits.<br>*"WriteSWLimits"* | The robot stands outside the new limits. Move it inside first, or choose limits that contain its position. |
| `16#8C54` | `ERR_SWLIMITS_NOT_ALLOWED_DURING_MOVE`<br>*Server:* Setting the limits is not possible while a motion is active.<br>*"WriteSWLimits"* | Write the software limits while the robot stands still. |
| `16#8C55` | `ERR_POSITION_NOT_REACHABLE`<br>Position not reachable. | The robot cannot reach this position (outside its workspace or limits, or no solution for the configuration). Check the target, tool, frame and `ConfigMode`. |
| `16#8C56` | `ERR_OPMODE_CHANGE_NOT_POSSIBLE_BY_PLC`<br>*Server:* Change of operation mode by the PLC not possible. The RC must be in an "External" operation mode.<br>*"SetOperationMode"* | The robot is in a local operation mode. Select an *External* mode at the robot first. |
| `16#8C57` | `ERR_AUXPOINT_IDENTICAL_WITH_OTHER_POS`<br>*Server:* Auxpoint must not be identical to start or end position of the motion.<br>*"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"* | The auxiliary point of the circle must differ from the start and the end point. |
| `16#8C58` | `ERR_AUXPOINT_INVALID`<br>*Server:* Auxpoint invalid.<br>*"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"* | No circle passes through these points (e.g. all on one line). Choose another auxiliary point. |
| `16#8C59` | `ERR_CALC_NOT_POSSIBLE_BY_POS`<br>*Server:* Supplied positions must not be identical or at a larger distance apart.<br>*"CalculateTool", "CalculateFrame"* | The taught positions are identical or too far apart. Teach them again. |
| `16#8C60` | `ERR_CALC_NOT_POSSIBLE_BY_PARA`<br>*Server:* Calculation not possible with the given parameters.<br>*"CalculateTool", "CalculateFrame"* | The calculation is not possible with these parameters. Check the mode and the positions. |
| `16#8C61` | `ERR_CALC_NOT_POSSIBLE_BY_POS_ON_LINE`<br>*Server:* Positions must not be on one line.<br>*"CalculateTool", "CalculateFrame"* | The taught positions lie on one line. Teach points that span a plane. |
| `16#8C62` | `ERR_INV_KINEMATIC_NO_SOLUTION`<br>*Server:* No solution found for the given CartesianPosition.<br>*"CalculateInverseKinematic"* | No joint position reaches this Cartesian position. Check position, tool and frame. |
| `16#8C63` | `ERR_INV_KINEMATIC_SOLUTION_OUTSIDE_SWLIMITS`<br>*Server:* Solution is outside of the hardware limits.<br>*"CalculateInverseKinematic", "CalculateForwardKinematic"* | The solution exists but is outside the limits of the joints. Choose another position or configuration. |
| `16#8C64` | `ERR_PARAM_WRITE_PROTECTED`<br>*Server:* The selected parameter is write protected and can thus not be changed.<br>*"WriteSystemVariable"* | This system variable is read-only. |
| `16#8C65` | `ERR_POS_INDEX_OUT_OF_RANGE`<br>*Server:* Number of received positions exceeds the maximum expected number (index out of range).<br>*"CalculateTool", "CalculateFrame"* | More positions than the mode needs. Send only the required positions. |
| `16#8C66` | `ERR_POS_INDEX_MISMATCH`<br>*Server:* Number of received positions does not correspond to the required number for the selected mode.<br>*"CalculateTool", "CalculateFrame"* | The number of positions does not fit the selected mode. See the block page. |
| `16#8C67` | `ERR_MAXIMUM_DISTANCE_EXCEEDED`<br>The defined MaximumDistance to the given target JointPosition has been exceeded. Move closer to the target or increase the MaximumDistance. | The robot is farther from the reference position than `MaximumDistance`. Move it closer or increase the value with care. |
| `16#8C68` | `ERR_INVALID_SAFEREFERENCE_POSITION`<br>The given JointPosition does not match the RAs safe referencing position. | The position is not a safe reference position of this robot. Read the valid ones with [MC_ReadSafeReferencePositionFB](FunctionBlocks-Additional-MC_ReadSafeReferencePositionFB). |
| `16#8C69` | `ERR_SAFETY_SENSOR_NOT_TRIGGERED`<br>The safety sensor did not trigger. | The safety sensor did not respond at the reference position. Check the sensor and the position. |
| `16#8C70` | `ERR_RESTART_WHILE_ROBOT_MOVING`<br>Restart is only possible if the robot is not moving. | Stop the robot first, then restart. |
| `16#8C71` | `ERR_UNSUPPORTED_COMBINED_JOG`<br>Simultaneous rotational and translational jog is not supported. | Jog either linear or rotational axes, not both at once. |
| `16#8C72` | `ERR_GROUPRESET_PENDING_MESSAGES`<br>GroupReset not possible, as not all messages were transmitted yet. | Not all messages are transferred yet. Repeat GroupReset after a moment. |

## Invalid parameter values (robot)

<a id="invalid-values"></a>

The robot controller checked a value and found it outside its range. The ranges depend on the
robot; its documentation tells the allowed values.

| &nbsp;&nbsp;&nbsp;Code&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Name and meaning&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | What to do |
|---|---|---|
| `16#8D01` | `ERR_INVALID_PARAM_ACCELERATION_RATE`<br>*Server:* Invalid parameter value - AccelerationRate.<br>*blocks with "AccelerationRate"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D03` | `ERR_INVALID_PARAM_BLENDING_MODE`<br>*Server:* Invalid parameter value - BlendingMode.<br>*blocks with "BlendingMode"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D04` | `ERR_INVALID_PARAM_BLENDING_PARA`<br>*Server:* Invalid parameter value - BlendingParameter.<br>*blocks with "BlendingParameter"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D05` | `ERR_INVALID_PARAM_CONFIGMODE_ELBOW`<br>*Server:* Invalid parameter value - ConfigMode Elbow.<br>*blocks with "ConfigMode"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D06` | `ERR_INVALID_PARAM_DECELERATION_RATE`<br>*Server:* Invalid parameter value - DecelerationRate.<br>*blocks with "DecelerationRate"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D07` | `ERR_INVALID_PARAM_VALUE_ZERO`<br>*Server:* Invalid parameter value - No value greater than zero.<br>*"WriteDefaultDynamics", "WriteReferenceDynamics"* | At least one value must be greater than 0. Pass a negative value for values you do not want to change. |
| `16#8D08` | `ERR_INVALID_PARAM_FRAMENO`<br>*Server:* Invalid parameter value - FrameNo.<br>*blocks with "FrameNo"* | The number is out of range or does not exist on the robot. Use a defined tool / frame. |
| `16#8D09` | `ERR_INVALID_PARAM_INC_ROTATION`<br>*Server:* Invalid parameter value - IncrementalRotation.<br>*"GroupJog"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D10` | `ERR_INVALID_PARAM_INC_TRANSLATION`<br>*Server:* Invalid parameter value - IncrementalTranslation.<br>*"GroupJog"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D11` | `ERR_INVALID_PARAM_JERK_RATE`<br>*Server:* Invalid parameter value - JerkRate.<br>*blocks with "JerkRate"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D12` | `ERR_INVALID_PARAM_JOG_POS_AND_JOG_NEG`<br>*Server:* Invalid parameter value - Control Positive and negative jog direction was active at the same time.<br>*"GroupJog"* | Positive and negative direction of one axis were set at the same time. Set only one. |
| `16#8D13` | `ERR_INVALID_PARAM_JOINT_POS`<br>*Server:* Invalid parameter value - JointPosition.<br>*blocks with "JointPosition"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D14` | `ERR_INVALID_PARAM_LIFE_SIGN_TIMEOUT`<br>*Server:* Invalid parameter value - LifesignTimeout.<br>*"ExchangeConfiguration"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D15` | `ERR_INVALID_PARAM_SWLIMITS`<br>*Server:* Invalid parameter value - SoftwareLimits all values must not be zero.<br>*"WriteRobotSWLimits"* | All limits are 0. Give the limits you want to set. |
| `16#8D16` | `ERR_INVALID_PARAM_LIMITVALUES`<br>*Server:* Invalid parameter value - LimitValues.<br>*"WriteRobotSWLimits"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D17` | `ERR_INVALID_PARAM_LOADNO`<br>*Server:* Invalid parameter value - LoadNo.<br>*blocks with "LoadNo"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D18` | `ERR_INVALID_PARAM_LOG_LEVEL`<br>*Server:* Invalid parameter value - LogLevel.<br>*"ExchangeConfiguration"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D21` | `ERR_INVALID_PARAM_MODE`<br>*Server:* Invalid parameter value - Mode.<br>*blocks with "Mode"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D22` | `ERR_INVALID_PARAM_ORI_MODE`<br>*Server:* Invalid parameter value - OriMode.<br>*blocks with "OriMode"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D23` | `ERR_INVALID_PARAM_OVERRIDE`<br>*Server:* Invalid parameter value - Override.<br>*blocks with "Override"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D24` | `ERR_INVALID_PARAM_POSITION`<br>*Server:* Invalid parameter value - Position.<br>*blocks with "Position"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D25` | `ERR_INVALID_PARAM_REF_DYNAMICS_LESS_THAN_ZERO`<br>*Server:* Invalid parameter value - ReferenceDynamics all values less than zero.<br>*"WriteReferenceDynamics"* | All reference dynamics are negative ("do not change"); nothing would be written. Set at least one value. |
| `16#8D26` | `ERR_INVALID_PARAM_ACCELERATION`<br>*Server:* Invalid parameter value - Acceleration.<br>*blocks with "Acceleration"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D27` | `ERR_INVALID_PARAM_DECELERATION`<br>*Server:* Invalid parameter value - Deceleration.<br>*blocks with "Deceleration"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D28` | `ERR_INVALID_PARAM_JERK`<br>*Server:* Invalid parameter value - Jerk.<br>*blocks with "Jerk"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D29` | `ERR_INVALID_PARAM_VELOCITY`<br>*Server:* Invalid parameter value - Velocity.<br>*blocks with "Velocity"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D30` | `ERR_INVALID_PARAM_RETURN_MODE`<br>*Server:* Invalid parameter value - ReturnMode.<br>*"ReturnToPrimary"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D31` | `ERR_INVALID_PARAM_TARGET_SEQUENCE`<br>*Server:* Invalid parameter value - TargetSequence.<br>*"SetSequence"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D32` | `ERR_INVALID_PARAM_OPERATION_MODE`<br>*Server:* Invalid parameter value - OperationMode.<br>*"SetOperationMode"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D33` | `ERR_INVALID_PARAM_SYNC_REACTION`<br>*Server:* Invalid parameter value - SyncReaction.<br>*"LRob_ExchangeConfiguration"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D34` | `ERR_INVALID_PARAM_TIME`<br>*Server:* Invalid parameter value - Time.<br>*blocks with "Time"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D35` | `ERR_INVALID_PARAM_TOOLNO`<br>*Server:* Invalid parameter value - ToolNo.<br>*blocks with "ToolNo"* | The number is out of range or does not exist on the robot. Use a defined tool / frame. |
| `16#8D36` | `ERR_INVALID_PARAM_TRAJECTORY_MODE`<br>*Server:* Invalid parameter value - TrajectoryMode.<br>*"ReturnToPrimary"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D37` | `ERR_INVALID_PARAM_TURN_MODE`<br>*Server:* Invalid parameter value - TurnMode.<br>*blocks with "TurnMode"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D38` | `ERR_INVALID_PARAM_VELOCITY_MODE`<br>*Server:* Invalid parameter value - VelocityRate.<br>*blocks with "VelocityRate"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D39` | `ERR_INVALID_PARAM_WAIT_FOR_NR_OF_CMD`<br>*Server:* Invalid parameter value - WaitForNrOfCmd.<br>*"LRob_ExchangeConfiguration"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D40` | `ERR_INVALID_PARAM_CONFIG_MODE_SHOULDER`<br>*Server:* Invalid parameter value - ConfigMode Shoulder.<br>*blocks with "ConfigMode"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D41` | `ERR_INVALID_PARAM_CONFIG_MODE_WRIST`<br>*Server:* Invalid parameter value - ConfigMode Wrist.<br>*blocks with "ConfigMode"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D42` | `ERR_INVALID_PARAM_STEP_MODE`<br>*Server:* Invalid parameter value - StepMode.<br>*blocks with "StepMode"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D43` | `ERR_STEP_MODE_NOT_VALID`<br>*Server:* The supplied StopMode is not valid. Use 0, 1, or 2.<br>*"StopSubprogram"* | `StopMode` must be 0, 1 or 2. |
| `16#8D44` | `ERR_STOP_MODE_2_TARGETID_NEG1`<br>*Server:* When StopMode 2: (Stop all subprograms) is selected, the TargetID must be -1.<br>*"StopSubprogram"* | With `StopMode` 2 (stop all) set `TargetID` to -1. |
| `16#8D45` | `ERR_STOP_MODE_0_TARGETID_NOT_NEG1`<br>*Server:* When StopMode 0: (Stop via JobID) is selected, the TargetID must NOT be -1.<br>*"StopSubprogram"* | With `StopMode` 0 (by JobID) give the JobID in `TargetID`. |
| `16#8D46` | `ERR_STOP_MODE_1_TARGETID_NOT_NEG1`<br>*Server:* When StopMode 1: (Stop via InstanceID) is selected, the TargetID must NOT be -1.<br>*"StopSubprogram"* | With `StopMode` 1 (by InstanceID) give the InstanceID in `TargetID`. |
| `16#8D47` | `ERR_INVALID_PARAM_INDEX_OUT_OF_RANGE`<br>*Server:* Invalid parameter value - Index out of range.<br>*all blocks* | An index is outside the range of the robot. See the robot documentation for the available numbers. |
| `16#8D48` | `ERR_INVALID_PARAM_SAME_INDEX_MULTIPLE_TIMES`<br>*Server:* Invalid parameter value - Same index was used multiple times.<br>*"WriteDigitalOutputs", "WriteIntegers", "WriteReals", "WriteAnalogOutputs", "ReadDigitalInputs", "ReadDigitalOutputs", "ReadIntegers", "ReadReals"* | The same index appears twice in one command. Use each index once. |
| `16#8D49` | `ERR_INVALID_PARAM_MASS_EXCEEDS_PAYLOAD`<br>*Server:* Invalid parameter value - Specified mass greater than the maximum RA payload.<br>*"WriteLoad"* | The mass is above the payload of the robot. Check the load data. |
| `16#8D50` | `ERR_INVALID_PARAM_AT_LEAST_ONE_INDEX_REQUIRED`<br>*Server:* Invalid parameter value - At least one index must not be 0 and result in a read/write operation.<br>*"WriteDigitalOutputs", "WriteIntegers", "WriteReals", "WriteAnalogOutputs", "ReadDigitalInputs", "ReadDigitalOutputs", "ReadIntegers", "ReadReals"* | All indexes are 0, so nothing is read or written. Set at least one index. |
| `16#8D51` | `ERR_INVALID_PARAM_MESSAGE_LEVEL`<br>*Server:* Invalid parameter value - MessageLevel must be between 0-28.<br>*"ReadMessages"* | The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default. |
| `16#8D52` | `ERR_INVALID_PARAM_EMITTERID_EQUALS_LISTENERID`<br>Invalid param emitterid equals listenerid. | A command must not listen to its own trigger. Use different IDs. |
| `16#8D53` | `ERR_INVALID_PARAM_EMITTERID_INCOMPATIBLE_ACTION`<br>Invalid param emitterid incompatible action. | The trigger cannot start this kind of action. See [Triggers](Concepts-Triggers). |
| `16#8D54` | `ERR_INVALID_PARAM_TRIGGER_MODE_UNKNOWN`<br>Invalid param trigger mode unknown. | Undefined trigger mode. Use a value of the enumeration. |
| `16#8D55` | `ERR_INVALID_PARAM_BIT_INDEX_OUT_OF_RANGE`<br>Invalid param bit index out of range. | The bit index is outside the range of the robot. |
| `16#8D56` | `ERR_INVALID_PARAM_LISTENERID_INCOMPATIBLE_TRIGGER`<br>Invalid param listenerid incompatible trigger. | This command cannot be started by that trigger. |
| `16#8D57` | `ERR_INVALID_PARAM_TRIGGER_PARAMETER_OUT_OF_RANGE`<br>Invalid param trigger parameter out of range. | A trigger parameter (distance, time, value) is out of range. |
| `16#8D58` | `ERR_INVALID_PARAM_TRIGGER_START_BEHIND_END`<br>Invalid param trigger start behind end. | The start of the trigger window lies behind its end. Swap or correct the values. |
| `16#8D59` | `ERR_INVALID_PARAM_TRIGGER_ERROR_MODE_UNKNOWN`<br>Invalid param trigger error mode unknown. | Undefined error mode of the trigger. Use a value of the enumeration. |
| `16#8D60` | `ERR_INVALID_PARAM_REACTION_MODE_UNKNOWN`<br>Invalid param reaction mode unknown. | Undefined reaction mode. Use a value of the enumeration. |
| `16#8D61` | `ERR_INVALID_PARAM_CIRCPLANE_MISMATCH_CIRCMODE`<br>*Server:* Invalid parameter value - CircPlane does not match CircMode.<br>*"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"* | The circle parameters do not fit together: `CircPlane`, `Tolerance` and `Angle` belong to certain `CircMode`s only. See [Motion parameters](Concepts-MotionParameters) and the block page. |
| `16#8D62` | `ERR_INVALID_PARAM_CIRCMODE_OUT_OF_RANGE`<br>*Server:* Invalid parameter value - CircMode outside of the allowed range 0..3.<br>*"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"* | The circle parameters do not fit together: `CircPlane`, `Tolerance` and `Angle` belong to certain `CircMode`s only. See [Motion parameters](Concepts-MotionParameters) and the block page. |
| `16#8D63` | `ERR_INVALID_PARAM_TOLERANCE_ONLY_CIRCMODE_1`<br>*Server:* Invalid parameter value - Tolerance must only be used for CircMode 1.<br>*"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"* | The circle parameters do not fit together: `CircPlane`, `Tolerance` and `Angle` belong to certain `CircMode`s only. See [Motion parameters](Concepts-MotionParameters) and the block page. |
| `16#8D64` | `ERR_INVALID_PARAM_ANGLE_ONLY_CIRCMODE_2`<br>*Server:* Invalid parameter value - Angle must only be used for CircMode 2.<br>*"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"* | The circle parameters do not fit together: `CircPlane`, `Tolerance` and `Angle` belong to certain `CircMode`s only. See [Motion parameters](Concepts-MotionParameters) and the block page. |
| `16#8D65` | `ERR_INVALID_PARAM_PATH_CHOICE_OUT_OF_RANGE`<br>*Server:* Invalid parameter value - PathChoice outside of the allowed range 0..1. | The circle parameters do not fit together: `CircPlane`, `Tolerance` and `Angle` belong to certain `CircMode`s only. See [Motion parameters](Concepts-MotionParameters) and the block page. |
| `16#8D66` | `ERR_INVALID_PARAM_SHIFT_MODE_OUT_OF_RANGE`<br>*Server:* Invalid parameter value - Mode outside of the allowed range 0..4.<br>*"ShiftPosition"* | The parameters of ShiftPosition do not fit the selected mode. See the block page. |
| `16#8D67` | `ERR_INVALID_PARAM_ROTATION_ANGLE_ONLY_MODE_3`<br>*Server:* Invalid parameter value - RotationAngle only allowed in mode 3.<br>*"ShiftPosition"* | The parameters of ShiftPosition do not fit the selected mode. See the block page. |
| `16#8D68` | `ERR_INVALID_PARAM_TRANSFORMATION_PARAM_2_INVALID`<br>*Server:* Invalid parameter value - TransformationParameter_2 value does not match the selected mode.<br>*"ShiftPosition"* | The parameters of ShiftPosition do not fit the selected mode. See the block page. |
| `16#8D69` | `ERR_INVALID_PARAM_TOOLNO_OUT_OF_RANGE`<br>*Server:* Invalid parameter value - ToolNo outside of the allowed range 0..254 or does not exist on the RC.<br>*"CalculateTool", "CalculateFrame"* | The number is out of range or does not exist on the robot. Use a defined tool / frame. |
| `16#8D70` | `ERR_INVALID_PARAM_FRAMENO_OUT_OF_RANGE`<br>*Server:* Invalid parameter value - FrameNo outside of the allowed range 0..254 or does not exist on the RC.<br>*"CalculateCartesianPosition"* | The number is out of range or does not exist on the robot. Use a defined tool / frame. |
| `16#8D71` | `ERR_INVALID_PARAM_TARGET_TOOLNO_OUT_OF_RANGE`<br>*Server:* Invalid parameter value - TargetToolNo outside of the allowed range 0..254 or does not exist on the RC.<br>*"CalculateCartesianPosition"* | The number is out of range or does not exist on the robot. Use a defined tool / frame. |
| `16#8D72` | `ERR_INVALID_PARAM_TARGET_FRAMENO_OUT_OF_RANGE`<br>*Server:* Invalid parameter value - TargetFrameNo outside of the allowed range 0..254 or does not exist on the RC.<br>*"CalculateCartesianPosition"* | The number is out of range or does not exist on the robot. Use a defined tool / frame. |
| `16#8D73` | `ERR_INVALID_PARAM_ERR_TOOLNO_INVALID`<br>*Server:* Invalid parameter value - ToolNo outside of the allowed range 0..254 or does not exist on the RC.<br>*"CalculateCartesianPosition"* | The number is out of range or does not exist on the robot. Use a defined tool / frame. |
| `16#8D74` | `ERR_INVALID_PARAM_PARAMETER_ID_INVALID`<br>*Server:* Invalid parameter value - ParameterID does not exist on the RC.<br>*"ReadSystemVariable", "WriteSystemVariable"* | The system variable or its sub-parameter does not exist on the robot, or does not take a sub-parameter. See the robot documentation. |
| `16#8D75` | `ERR_INVALID_PARAM_SUB_PARAMETER_ID_INVALID`<br>*Server:* Invalid parameter value - SubParameterID does not exist on the RC for the supplied ParameterID.<br>*"ReadSystemVariable", "WriteSystemVariable"* | The system variable or its sub-parameter does not exist on the robot, or does not take a sub-parameter. See the robot documentation. |
| `16#8D76` | `ERR_INVALID_PARAM_SUB_PARAMETER_MUST_BE_ZERO`<br>*Server:* Invalid parameter value - SubParameterID must be 0 for a parameter without subparameters.<br>*"ReadSystemVariable", "WriteSystemVariable"* | The system variable or its sub-parameter does not exist on the robot, or does not take a sub-parameter. See the robot documentation. |
| `16#8D77` | `ERR_INVALID_PARAM_SUB_PARAMETER_MUST_NOT_BE_ZERO`<br>*Server:* Invalid parameter value - SubParameterID must not be 0 for a parameter with subparameters.<br>*"ReadSystemVariable", "WriteSystemVariable"* | The system variable or its sub-parameter does not exist on the robot, or does not take a sub-parameter. See the robot documentation. |
| `16#8D78` | `ERR_INVALID_PARAM_DATA_TYPE_OUT_OF_RANGE`<br>*Server:* Invalid parameter value - DataType outside of the allowed range 1..13.<br>*"WriteSystemVariable"* | The data type does not fit the system variable. Use the data type of the variable. |
| `16#8D79` | `ERR_INVALID_PARAM_DATA_TYPE_MISMATCH`<br>*Server:* Invalid parameter value - DataType does not match the data type of the parameter.<br>*"WriteSystemVariable"* | The data type does not fit the system variable. Use the data type of the variable. |
| `16#8D80` | `ERR_INVALID_PARAM_DATA_0_INVALID`<br>*Server:* Invalid parameter value - Data_0 contains invalid data for the target parameter.<br>*"WriteSystemVariable"* | The data value does not fit the system variable. Check data type and range of the variable in the robot documentation. |
| `16#8D81` | `ERR_INVALID_PARAM_DATA_1_INVALID`<br>*Server:* Invalid parameter value - Data_1 contains invalid data for the target parameter.<br>*"WriteSystemVariable"* | The data value does not fit the system variable. Check data type and range of the variable in the robot documentation. |
| `16#8D82` | `ERR_INVALID_PARAM_DATA_2_INVALID`<br>*Server:* Invalid parameter value - Data_2 contains invalid data for the target parameter.<br>*"WriteSystemVariable"* | The data value does not fit the system variable. Check data type and range of the variable in the robot documentation. |
| `16#8D83` | `ERR_INVALID_PARAM_DATA_3_INVALID`<br>*Server:* Invalid parameter value - Data_3 contains invalid data for the target parameter.<br>*"WriteSystemVariable"* | The data value does not fit the system variable. Check data type and range of the variable in the robot documentation. |
| `16#8D84` | `ERR_INVALID_PARAM_DATA_4_INVALID`<br>*Server:* Invalid parameter value - Data_4 contains invalid data for the target parameter.<br>*"WriteSystemVariable"* | The data value does not fit the system variable. Check data type and range of the variable in the robot documentation. |
| `16#8D85` | `ERR_INVALID_PARAM_DATA_5_INVALID`<br>*Server:* Invalid parameter value - Data_5 contains invalid data for the target parameter.<br>*"WriteSystemVariable"* | The data value does not fit the system variable. Check data type and range of the variable in the robot documentation. |
| `16#8D86` | `ERR_INVALID_PARAM_DATA_6_INVALID`<br>*Server:* Invalid parameter value - Data_6 contains invalid data for the target parameter.<br>*"WriteSystemVariable"* | The data value does not fit the system variable. Check data type and range of the variable in the robot documentation. |
| `16#8D87` | `ERR_INVALID_PARAM_DATA_7_INVALID`<br>*Server:* Invalid parameter value - Data_7 contains invalid data for the target parameter.<br>*"WriteSystemVariable"* | The data value does not fit the system variable. Check data type and range of the variable in the robot documentation. |
| `16#8D88` | `ERR_INVALID_PARAM_REFERENCE_FRAME_OUT_OF_RANGE`<br>*Server:* Invalid parameter value - ReferenceFrame outside of the allowed range 0..254 or does not exist on the RC.<br>*"CalculateFrame"* | The number is out of range or does not exist on the robot. Use a defined tool / frame. |
| `16#8D89` | `ERR_INVALID_PARAM_LOAD_IX_OUT_OF_RANGE`<br>Invalid param load ix out of range. | A value of the load (inertia or center of mass) is outside the range of the robot. Check the load data. |
| `16#8D90` | `ERR_INVALID_PARAM_LOAD_IY_OUT_OF_RANGE`<br>Invalid param load iy out of range. | A value of the load (inertia or center of mass) is outside the range of the robot. Check the load data. |
| `16#8D91` | `ERR_INVALID_PARAM_LOAD_IZ_OUT_OF_RANGE`<br>Invalid param load iz out of range. | A value of the load (inertia or center of mass) is outside the range of the robot. Check the load data. |
| `16#8D92` | `ERR_INVALID_PARAM_LOAD_RX_OUT_OF_RANGE`<br>Invalid param load rx out of range. | A value of the load (inertia or center of mass) is outside the range of the robot. Check the load data. |
| `16#8D93` | `ERR_INVALID_PARAM_LOAD_RY_OUT_OF_RANGE`<br>Invalid param load ry out of range. | A value of the load (inertia or center of mass) is outside the range of the robot. Check the load data. |
| `16#8D94` | `ERR_INVALID_PARAM_LOAD_RZ_OUT_OF_RANGE`<br>Invalid param load rz out of range. | A value of the load (inertia or center of mass) is outside the range of the robot. Check the load data. |
| `16#8D95` | `ERR_INVALID_PARAM_SERVER_LOG_ID_UNKNOWN`<br>Invalid param server log id unknown. | No server log with this ID. Use -1 for the latest or the ID from CreateServerLog. |
| `16#8D96` | `ERR_INVALID_PARAM_SERVER_LOG_START_LINE_UNKNOWN`<br>Invalid param server log start line unknown. | `StartLine` is behind the end of the log. |
| `16#8D97` | `ERR_INVALID_PARAM_SERVER_LOG_CONTEXT_FILTER_UNKNOWN`<br>Invalid param server log context filter unknown. | A context in `ContextFilter` is unknown to the robot. |
| `16#8D98` | `ERR_INVALID_PARAM_CIRCMODE_UNKNOWN`<br>Invalid param circmode unknown. | Undefined `CircMode`. Use a value of [CircMode](Enumerations-CircMode). |

## Optional values not supported

<a id="optional"></a>

The value is valid in SRCI, but optional, and this robot does not support it. Use a value that the
robot supports – typically the default of the parameter.

| &nbsp;&nbsp;&nbsp;Code&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Name and meaning&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | What to do |
|---|---|---|
| `16#8E03` | `ERR_OPTIONAL_PARAM_DECELERATION_RATE_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - DecelerationRate.<br>*blocks with "DecelerationRate"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E04` | `ERR_OPTIONAL_PARAM_JERK_RATE_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - JerkRate.<br>*blocks with "JerkRate"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E05` | `ERR_OPTIONAL_PARAM_BLENDING_MODE_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - BlendingMode.<br>*blocks with "BlendingMode"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E06` | `ERR_OPTIONAL_PARAM_TIME_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - Time.<br>*blocks with "Time"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E07` | `ERR_OPTIONAL_PARAM_POSITION_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - Position.<br>*blocks with "Position"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E08` | `ERR_OPTIONAL_PARAM_ORI_MODE_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - OriMode.<br>*blocks with "OriMode"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E09` | `ERR_OPTIONAL_PARAM_CONFIG_MODE_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - ConfigMode.<br>*blocks with "ConfigMode"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E10` | `ERR_OPTIONAL_PARAM_TURN_MODE_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - TurnMode.<br>*blocks with "TurnMode"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E11` | `ERR_OPTIONAL_PARAM_TRAJECTORY_MODE_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - TrajectoryMode.<br>*"ReturnToPrimary"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E12` | `ERR_OPTIONAL_PARAM_OPERATION_MODE_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - OperationMode.<br>*"SetOperationMode"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E13` | `ERR_OPTIONAL_PARAM_INC_ROTATION_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - IncrementalRotation.<br>*"GroupJog"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E14` | `ERR_OPTIONAL_PARAM_INC_TRANSLATION_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - IncrementalTranslation.<br>*"GroupJog"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E16` | `ERR_OPTIONAL_PARAM_STEP_MODE_EXACT_STOP_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - StepMode Exact Stop.<br>*"EnableRobot"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E17` | `ERR_OPTIONAL_PARAM_STEP_MODE_BLENDING_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - StepMode Blending.<br>*"EnableRobot"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E19` | `ERR_CONFIG_MODES_MUST_BE_IDENTICAL`<br>Only identical config modes for shoulder, elbow and wrist are supported. | This robot needs the same `ConfigMode` for shoulder, elbow and wrist. |
| `16#8E20` | `ERR_OPTIONAL_PARAM_MODIFIED_CONVENTION_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - ModifiedConvention.<br>*"ReadDHParameter"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E21` | `ERR_OPTIONAL_PARAM_WAIT_AT_BLENDING_POINT_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - WaitAtBlendingPoint.<br>*"ExchangeConfig"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E22` | `ERR_OPTIONAL_PARAM_EXTERNAL_TCP_NOT_SUPPORTED`<br>*Server:* Optional parameter not supported - ExternalTCP.<br>*"CalculateTool", "CalculateFrame"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E23` | `ERR_OPTIONAL_PARAM_ANGLE_NOT_SUPPORTED`<br>*Server:* Optional parameter not supported - Angle.<br>*"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E24` | `ERR_OPTIONAL_PARAM_PATH_CHOICE_NOT_SUPPORTED`<br>*Server:* Optional parameter not supported - PathChoice.<br>*"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E25` | `ERR_OPTIONAL_PARAM_TOLERANCE_NOT_SUPPORTED`<br>*Server:* Optional parameter not supported - Tolerance.<br>*"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E26` | `ERR_OPTIONAL_PARAM_TRANSFORMATION_PARAM2_NOT_SUPPORTED`<br>*Server:* Optional parameter not supported - TransformationParameter_2.<br>*"ShiftPosition"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E27` | `ERR_OPTIONAL_PARAM_ROTATION_ANGLE_NOT_SUPPORTED`<br>*Server:* Optional parameter not supported - RotationAngle.<br>*"ShiftPosition"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E28` | `ERR_OPTIONAL_PARAM_VALUE_NOT_SUPPORTED`<br>*Server:* Optional parameter value not supported - Mode.<br>*"CalculateTool", "CalculateFrame"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E30` | `ERR_OPTIONAL_PARAM_RELATIVE_POS_NOT_SUPPORTED`<br>*Server:* Optional parameter not supported - RelativePosition.<br>*blocks with "RelativePosition"* | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E31` | `ERR_OPTIONAL_PARAM_MAXIMUM_DISTANCE_NOT_SUPPORTED`<br>Optional parameter not supported - Maximum Distance. | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E32` | `ERR_OPTIONAL_PARAM_CIRCMODE_VALUE_NOT_SUPPORTED`<br>Optional parameter value not supported - CircMode. | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E33` | `ERR_OPTIONAL_PARAM_IX_NOT_SUPPORTED`<br>Optional parameter not supported - IX. | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E34` | `ERR_OPTIONAL_PARAM_IY_NOT_SUPPORTED`<br>Optional parameter not supported - IY. | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E35` | `ERR_OPTIONAL_PARAM_IZ_NOT_SUPPORTED`<br>Optional parameter not supported - IZ. | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E36` | `ERR_OPTIONAL_PARAM_RX_NOT_SUPPORTED`<br>Optional parameter not supported - RX. | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E37` | `ERR_OPTIONAL_PARAM_RY_NOT_SUPPORTED`<br>Optional parameter not supported - RY. | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E38` | `ERR_OPTIONAL_PARAM_RZ_NOT_SUPPORTED`<br>Optional parameter not supported - RZ. | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |
| `16#8E39` | `ERR_OPTIONAL_PARAM_INCREMENTAL_JOG_NOT_SUPPORTED`<br>Optional parameter not supported - IncrementalJog. | This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page). |

## Command not possible

<a id="command"></a>

The command as a whole cannot be executed now: not implemented by the robot, a second instance not
allowed, the wrong sequence, local operation mode.

| &nbsp;&nbsp;&nbsp;Code&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Name and meaning&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | What to do |
|---|---|---|
| `16#8F04` | `ERR_EMITTER_ID_MUST_NOT_BE_ZERO`<br>*Server:* Specified Emitter ID must not be 0.<br>*blocks with "EmitterID"* | A trigger function needs an `EmitterID` &gt; 0. |
| `16#8F10` | `ERR_INVALID_PARAM_EXECUTION_MODE`<br>*Server:* Invalid parameter value - Execution mode.<br>*all blocks* | The execution mode is not allowed for this command. Check `ProcessingMode`. |
| `16#8F11` | `ERR_CMD_NOT_IMPLEMENTED`<br>*Server:* Command not implemented.<br>*all blocks* | The robot does not implement this command, although it may report it. Use another block; tell the vendor. |
| `16#8F12` | `ERR_CMD_ONLY_ONE_INSTANCE_ALLOWED`<br>*Server:* Only one instance of this command is allowed.<br>*"EnableRobot", "GroupJog", "ReturnToPrimary", "ExchangeConfig"* | Only one instance of this command may run (EnableRobot, GroupJog, ReturnToPrimary, ExchangeConfiguration). Use one block instance and wait until the old command has ended; after a disable some robots need a short pause. |
| `16#8F13` | `ERR_CMD_REQUIRES_INTERRUPT_OR_IDLE_STATE`<br>*Server:* Command requires an active interrupt or idle state to be executed.<br>*"GroupJog", "ReturnToPrimary"* | Interrupt the motion (GroupInterrupt) or wait until the robot is idle, then jog or return. |
| `16#8F14` | `ERR_CMD_NOT_ALLOWED_DURING_ACTIVE_INTERRUPT`<br>*Server:* Command cannot be executed during active interrupt.<br>*"ReturnToPrimary"* | ReturnToPrimary is not possible while the interrupt is still in progress. Wait until the robot stands. |
| `16#8F15` | `ERR_SECONDARY_SEQUENCE_BLOCKED_BY_CMD`<br>*Server:* Secondary sequence is blocked by command (e.g. GroupJog, ReturnToPrimary). No other commands may be buffered in secondary sequence All commands processed in secondary sequence. | GroupJog or ReturnToPrimary occupies the secondary sequence. End it first. |
| `16#8F16` | `ERR_SECONDARY_SEQUENCE_NOT_ACTIVE`<br>*Server:* The secondary sequence is not active. Commands may only be buffered in this sequence if it is active.<br>*blocks with "SequenceFlag"* | Switch to the secondary sequence first (GroupInterrupt, then a command of the secondary sequence or SetSequence). |
| `16#8F17` | `ERR_SECONDARY_SEQUENCE_NOT_EMPTY`<br>*Server:* Secondary sequence is not empty. The command requires the secondary sequence to be empty.<br>*"GroupJog", "ReturnToPrimary"* | Wait until the commands of the secondary sequence have ended. |
| `16#8F18` | `ERR_TRANSACTION_NOT_POSSIBLE_IN_STATE_MACHINE`<br>*Server:* Transaction not possible in the state machine.<br>*all blocks* | The robot cannot take this command in its current state. Check the state (enabled, sequence, error) and the order of your commands. |
| `16#8F19` | `ERR_CMD_NOT_POSSIBLE_BY_OP_MODE_LOCAL`<br>*Server:* Cannot execute command because current operation mode is local.<br>*that are not available in local modes* | The robot is in a local operation mode. Select an *External* mode at the robot. |
| `16#8F20` | `ERR_CMD_TYPE_OUT_OF_RANGE`<br>*Server:* Command type out of range.<br>*all blocks* | The robot does not know this command type. Check the SRCI version of the robot. |
| `16#8F21` | `ERR_CMD_NOT_POSSIBLE_DURING_CALL_SUB_PROGRAM`<br>*Server:* Execution of this CMD is not possible while CallSubprogram is in progress in the sequence.<br>*"SetSequence", "GroupJog"* | A subprogram runs in the sequence. Wait for its end before SetSequence or GroupJog. |
| `16#8F36` | `ERR_OPERATION_NOT_POSSIBLE_SEE_LOG`<br>*Server:* Operation not possible. See MessageLog for further information.<br>*all blocks* | The robot refused the operation; the message log tells why. |
| `16#8FFF` | `ERR_INTERNAL_ERROR_DURING_CMD`<br>*Server:* An RC internal error occurred during execution of this command. Check the message log for additional information.<br>*all blocks* | The robot had an internal error during the command. Read the message log; contact the vendor if it repeats. |

## Internal errors of the robot interpreter

<a id="internal"></a>

The robot interpreter could not decode or manage a command. These point to a problem in the
interface (telegram content, command register) rather than in your program; note the code and the
message log and contact the robot vendor if it repeats.

| &nbsp;&nbsp;&nbsp;Code&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Name and meaning&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | What to do |
|---|---|---|
| `16#9A01` | `ERR_INTERNAL_ERROR`<br>*Server:* Internal error. | The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats. |
| `16#9A02` | `ERR_DESERIALIZE_ERROR`<br>*Server:* Internal error in deserialize. | The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats. |
| `16#9A03` | `ERR_CMD_ID_OUT_OF_RANGE`<br>*Server:* CMD ID out of range 1.ACR_Length. | The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats. |
| `16#9A04` | `ERR_FRAGMENT_LENGTH_INVALID`<br>*Server:* Invalid fragment length. | The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats. |
| `16#9A05` | `ERR_CMD_PRIORITY_CHANGED`<br>*Server:* Command priority or type changed during runtime. | The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats. |
| `16#9A06` | `ERR_TRIED_TO_RESET_NONEMPTY_ACR_REGISTER`<br>*Server:* Tried to reset a non-empty ACR entry. | The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats. |
| `16#9A07` | `ERR_SEQUENCE_PAYLOAD_INVALID_LENGTH`<br>*Server:* Error: Invalid Sequence payload length (e.g., sequence payload length is specified 999 even if telegram length is only 100.). | The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats. |
| `16#9A08` | `ERR_ACTION_BYTE_INVALID`<br>*Server:* Invalid ActionByte. | The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats. |
| `16#9A09` | `ERR_CMD_PAYLOAD_LENGTH_INVALID`<br>*Server:* Invalid Command payload length. | The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats. |
| `16#9A10` | `ERR_CMD_PAYLOAD_POINTER_INVALID`<br>*Server:* Error: Invalid Command payload pointer (e.g., Out of bounds). | The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats. |
| `16#9A14` | `ERR_EXEC_MODE_CHANGE_ILLEGAL`<br>*Server:* Illegal Execution Mode change. | The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats. |

## Warnings

<a id="warnings"></a>

The command was executed, but something needs attention.

| &nbsp;&nbsp;&nbsp;Code&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Name and meaning&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | What to do |
|---|---|---|
| `16#7001` | `WARN_ACYCLIC_RANGE_PLC_TO_ROB_VERY_SMALL`<br>*Client:* Acyclic range client to server very small. | The telegram leaves little room for commands; large commands need several cycles. Consider a longer telegram. |
| `16#7002` | `WARN_ACYCLIC_RANGE_ROB_TO_PLC_VERY_SMALL`<br>*Client:* Acyclic range server to client very small. | The telegram leaves little room for responses. Consider a longer telegram. |
| `16#7003` | `WARN_TELEGRAM_NO_CHANGED_DURING_OPERATION`<br>*Client:* Telegram number was changed during operation. | The telegram configuration changed while connected. Reinitialize the RobotTask. |
| `16#7005` | `WARN_SAVE_TOOL_FAILED`<br>*Client:* Save Tool locally failed. Index not available in user data. | The robot sent data for an index the PLC array does not have. Increase the array (library parameter `…_MAX`). |
| `16#7006` | `WARN_SAVE_FRAME_FAILED`<br>*Client:* Save Frame locally failed. Index not available in user data. | The robot sent data for an index the PLC array does not have. Increase the array (library parameter `…_MAX`). |
| `16#7007` | `WARN_SAVE_LOAD_FAILED`<br>*Client:* Save Load locally failed. Index not available in user data. | The robot sent data for an index the PLC array does not have. Increase the array (library parameter `…_MAX`). |
| `16#7008` | `WARN_SAVE_WORKAREA_FAILED`<br>*Client:* Save WorkArea locally failed. Index not available in user data. | The robot sent data for an index the PLC array does not have. Increase the array (library parameter `…_MAX`). |
| `16#7009` | `WARN_TOOL_DATA_ARRAY_NOT_START_AT_ZERO`<br>*Client:* Array of tool data supplied to RobotTask does not start at 0. | The data array handed to the RobotTask must start at index 0. |
| `16#7010` | `WARN_TOOL_DATA_ARRAY_TOO_SHORT`<br>*Client:* Array of tool data supplied to RobotTask must be longer than the number of tools on the RC. | The data array is shorter than the data on the robot. Increase it (library parameter `…_MAX`). |
| `16#7011` | `WARN_TOOL_DATA_SYNC_MODE_INVALID`<br>*Client:* Tool data sync mode is invalid. | The synchronization mode of this data set is not allowed here (e.g. `AUTOMATIC` during the start-up); the data set is not compared. Choose a valid mode. |
| `16#7012` | `WARN_TOOL_NUMBER_SYNC_ERROR`<br>*Client:* Error Sync with Tool "NUMBER" (Please Enter a valid SyncMode). | The data differ and the mode does not say which side wins. Choose `CLIENT_TO_SERVER` or `SERVER_TO_CLIENT`. |
| `16#7013` | `WARN_TOOL_SYNC_BOTH_SIDES_CHANGED`<br>*Client:* Error Sync Data changed in both Sides with Tool "NUMBER" (Please Enter a valid SyncMode). | The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again. |
| `16#7015` | `WARN_FRAME_DATA_ARRAY_NOT_START_AT_ZERO`<br>*Client:* Array of frame data supplied to RobotTask does not start at 0. | The data array handed to the RobotTask must start at index 0. |
| `16#7016` | `WARN_FRAME_DATA_ARRAY_TOO_SHORT`<br>*Client:* Array of frame data supplied to RobotTask must be longer than the number of frames on the RC. | The data array is shorter than the data on the robot. Increase it (library parameter `…_MAX`). |
| `16#7017` | `WARN_FRAME_DATA_SYNC_MODE_INVALID`<br>*Client:* Frame data sync mode is invalid. | The synchronization mode of this data set is not allowed here (e.g. `AUTOMATIC` during the start-up); the data set is not compared. Choose a valid mode. |
| `16#7018` | `WARN_FRAME_NUMBER_SYNC_ERROR`<br>*Client:* Error Sync with Frame "NUMBER" (Please Enter a valid SyncMode). | The data differ and the mode does not say which side wins. Choose `CLIENT_TO_SERVER` or `SERVER_TO_CLIENT`. |
| `16#7019` | `WARN_FRAME_SYNC_BOTH_SIDES_CHANGED`<br>*Client:* Error Sync Data changed in both Sides with Frame "NUMBER" (Please Enter a valid SyncMode). | The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again. |
| `16#7021` | `WARN_LOAD_DATA_ARRAY_NOT_START_AT_ZERO`<br>*Client:* Array of load data supplied to RobotTask does not start at 0. | The data array handed to the RobotTask must start at index 0. |
| `16#7022` | `WARN_LOAD_DATA_ARRAY_TOO_SHORT`<br>*Client:* Array of load data supplied to RobotTask must be longer than the number of tools on the RC. | The data array is shorter than the data on the robot. Increase it (library parameter `…_MAX`). |
| `16#7023` | `WARN_LOAD_DATA_SYNC_MODE_INVALID`<br>*Client:* Load data sync mode is invalid. | The synchronization mode of this data set is not allowed here (e.g. `AUTOMATIC` during the start-up); the data set is not compared. Choose a valid mode. |
| `16#7024` | `WARN_LOAD_NUMBER_SYNC_ERROR`<br>*Client:* Error Sync with Load "NUMBER" (Please Enter a valid SyncMode). | The data differ and the mode does not say which side wins. Choose `CLIENT_TO_SERVER` or `SERVER_TO_CLIENT`. |
| `16#7025` | `WARN_LOAD_SYNC_BOTH_SIDES_CHANGED`<br>*Client:* Error Sync Data changed in both Sides with Load "NUMBER" (Please Enter a valid SyncMode). | The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again. |
| `16#7027` | `WARN_WORK_AREA_ARRAY_NOT_START_AT_ZERO`<br>*Client:* Array of workarea data supplied to RobotTask does not start at 0. | The data array handed to the RobotTask must start at index 0. |
| `16#7028` | `WARN_WORK_AREA_ARRAY_TOO_SHORT`<br>*Client:* Array of workarea data supplied to RobotTask must be longer than the number of tools on the RC. | The data array is shorter than the data on the robot. Increase it (library parameter `…_MAX`). |
| `16#7029` | `WARN_WORK_AREA_SYNC_MODE_INVALID`<br>*Client:* Workarea data sync mode is invalid. | The synchronization mode of this data set is not allowed here (e.g. `AUTOMATIC` during the start-up); the data set is not compared. Choose a valid mode. |
| `16#7030` | `WARN_WORK_AREA_NUMBER_SYNC_ERROR`<br>*Client:* Error Sync with WorkArea "NUMBER" (Please Enter a valid SyncMode). | The data differ and the mode does not say which side wins. Choose `CLIENT_TO_SERVER` or `SERVER_TO_CLIENT`. |
| `16#7031` | `WARN_WORK_AREA_SYNC_BOTH_SIDES_CHANGED`<br>*Client:* Error Sync Data changed in both Sides with WorkArea "NUMBER" (Please Enter a valid SyncMode). | The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again. |
| `16#7033` | `WARN_SW_LIMITS_SYNC_MODE_INVALID`<br>*Client:* Software limits data sync mode is invalid. | The synchronization mode of this data set is not allowed here (e.g. `AUTOMATIC` during the start-up); the data set is not compared. Choose a valid mode. |
| `16#7034` | `WARN_SW_LIMITS_SYNC_ERROR`<br>*Client:* Error Sync with Software Limits (Please Enter a valid SyncMode). | The data differ and the mode does not say which side wins. Choose `CLIENT_TO_SERVER` or `SERVER_TO_CLIENT`. |
| `16#7035` | `WARN_SW_LIMITS_SYNC_BOTH_SIDES_CHANGED`<br>*Client:* Error Sync Data changed in both Sides with Software Limits (Please Enter a valid SyncMode). | The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again. |
| `16#7037` | `WARN_DEFAULT_DYNAMICS_SYNC_MODE_INVALID`<br>*Client:* Default dynamics data sync mode is invalid. | The synchronization mode of this data set is not allowed here (e.g. `AUTOMATIC` during the start-up); the data set is not compared. Choose a valid mode. |
| `16#7038` | `WARN_DEFAULT_DYNAMICS_SYNC_ERROR`<br>*Client:* Error Sync with Default Dynamics (Please Enter a valid SyncMode). | The data differ and the mode does not say which side wins. Choose `CLIENT_TO_SERVER` or `SERVER_TO_CLIENT`. |
| `16#7039` | `WARN_DEFAULT_DYNAMICS_SYNC_BOTH_SIDES_CHANGED`<br>*Client:* Error Sync Data changed in both Sides with Default Dynamics (Please Enter a valid SyncMode). | The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again. |
| `16#7041` | `WARN_REFERENCE_DYNAMICS_SYNC_MODE_INVALID`<br>*Client:* Reference dynamics data sync mode is invalid. | The synchronization mode of this data set is not allowed here (e.g. `AUTOMATIC` during the start-up); the data set is not compared. Choose a valid mode. |
| `16#7042` | `WARN_REFERENCE_DYNAMICS_SYNC_ERROR`<br>*Client:* Error Sync with Reference Dynamics (Please Enter a valid SyncMode). | The data differ and the mode does not say which side wins. Choose `CLIENT_TO_SERVER` or `SERVER_TO_CLIENT`. |
| `16#7043` | `WARN_REFERENCE_DYNAMICS_SYNC_BOTH_SIDES_CHANGED`<br>*Client:* Error Sync Data changed in both Sides with Reference Dynamics (Please Enter a valid SyncMode). | The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again. |
| `16#7044` | `WARN_TOOL_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD`<br>*Client:* Synchronization of tool is not possible due to error in the read or write tool cmd. See dedicated message log entry for more information. | Reading or writing the data failed; the message of that command tells why (often a value the robot refuses). |
| `16#7045` | `WARN_FRAME_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD`<br>*Client:* Synchronization of frame is not possible due to error in the read or write frame cmd. See dedicated message log entry for more information. | Reading or writing the data failed; the message of that command tells why (often a value the robot refuses). |
| `16#7046` | `WARN_LOAD_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD`<br>*Client:* Synchronization of load is not possible due to error in the read or write load cmd. See dedicated message log entry for more information. | Reading or writing the data failed; the message of that command tells why (often a value the robot refuses). |
| `16#7047` | `WARN_SW_LIMITS_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD`<br>*Client:* Synchronization of swLimits is not possible due to error in the read or write swLimits cmd. See dedicated message log entry for more information. | Reading or writing the data failed; the message of that command tells why (often a value the robot refuses). |
| `16#7048` | `WARN_REFERENCE_DYNAMICS_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD`<br>*Client:* Synchronization of referenceDynamics is not possible due to error in the read or write referenceDynamics cmd. See dedicated message log entry for more information. | Reading or writing the data failed; the message of that command tells why (often a value the robot refuses). |
| `16#7049` | `WARN_DEFAULT_DYNAMICS_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD`<br>*Client:* Synchronization of defaultDynamics is not possible due to error in the read or write defaultDynamics cmd. See dedicated message log entry for more information. | Reading or writing the data failed; the message of that command tells why (often a value the robot refuses). |
| `16#7050` | `WARN_LEGACY_SRCI_ENCODING`<br>*Client:* Using the legacy SRCI version encoding. It will not be compatible with the newest RC interpreter versions. | The robot uses an old version encoding. Update the robot interpreter if possible. |
| `16#7051` | `WARN_INVALID_ROBOT_STATE_MULTIPLE_CMDS_ACTIVE`<br>Invalid state of the robot (more than 1 CMD active). | The robot reports several active commands where one is expected. Check the message log. |
| `16#7052` | `WARN_WORK_AREA_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD`<br>*Client:* Synchronization of workarea is not possible due to error in the read or write load cmd. See dedicated message log entry for more information. | Reading or writing the data failed; the message of that command tells why (often a value the robot refuses). |
| `16#7301` | `WARN_HIGHPRIORITY_IGNORED_SEQ_MODE`<br>*Client:* HighPriority Input is ignored when a sequential ProcessingMode is selected.<br>*"WriteDigitalOutputs", "WriteIntegers", "WriteReals", "WriteAnalogOutputs"* | `HighPriority` has no effect for a command in a sequence; it was ignored. |
| `16#7303` | `WARN_CYCLIC_DATA_DISABLED_STILL_ACTIVE`<br>*Client:* Optional Cyclic data was disabled by the user but is still enabled until reinitialization of RobotTask.<br>*"ReadActualPositionCyclic"* | The optional cyclic data stay active until the RobotTask is initialized again. |
| `16#7605` | `WARN_ACR_FREE_ENTRIES_LOW`<br>*Client:* Number of free entries in the ACR is running out.<br>*all blocks* | The command register is almost full. Reset blocks that are done; keep fewer commands running at once. |
| `16#7606` | `WARN_PARAM_CHANGE_NOT_POSSIBLE_DEACTIVATE_FIRST_CTX`<br>Change of parameters relevant to the execution context (e.g. ProcessingMode, SequenceFlag) is not possible. Deactivate first. | `ProcessingMode` / `SequenceFlag` cannot change while the command is active. Deactivate it, then change. |
| `16#7607` | `WARN_PARAM_CHANGE_NOT_POSSIBLE_DEACTIVATE_FIRST`<br>Change of parameters is not possible. Deactivate first. | Parameters cannot change while the command is active. Deactivate it, then change. |
| `16#7A01` | `WARN_ACR_ALMOST_FULL`<br>*Server:* The ACR is almost full. Filling it completely disables the robot. Make sure to limit the number of commands in the system. | The command register of the robot is almost full; when it is full, the robot is disabled. Keep fewer commands running at once. |
| `16#7C03` | `WARN_FRAME_USED_IN_SEQUENCE`<br>*Server:* The Frame is currently used in the sequence.<br>*"WriteFrameData"* | The frame is used by buffered motions; they may still use the old values. Write frames while no motion uses them. |
| `16#7C04` | `WARN_TOOL_USED_IN_SEQUENCE`<br>*Server:* The Tool is currently used in the sequence.<br>*"WriteToolData"* | The tool is used by buffered motions; they may still use the old values. |
| `16#7C06` | `WARN_LOAD_USED_IN_SEQUENCE`<br>*Server:* The Load is currently used in the sequence.<br>*"WriteLoadData"* | The load is used by buffered motions; they may still use the old values. |
| `16#7C08` | `WARN_HOLD_TO_RUN_REQUIRES_MOTION_IN_SEQUENCE`<br>HoldToRun not possible. One motion command must be in the sequence when HoldToRun is activated. | HoldToRun has no effect without a motion in the sequence. Send the motion first. |
| `16#7C12` | `WARN_TRIGGER_EVENT_WITHOUT_ASSOCIATED_ACTION`<br>Trigger event was emitted but no associated Action exists for specified EmitterID. | A trigger fired, but no command listens to its `EmitterID`. Check the `ListenerID` of the action. |
| `16#7C13` | `WARN_TRIGGER_MODE2_NOT_SUPPORTED_FOR_ALL_MOVES`<br>Trigger Mode 2 (Distance in mm) is not possible for all move commands (e.g. MoveAxes). | A distance trigger in mm is not possible for every motion (e.g. axis motions). Use a time or percent trigger there. |
| `16#7C14` | `WARN_MONITORING_DOES_NOT_APPLY_TO_BUFFERED_CMDS`<br>*Server:* The monitoring does not apply to motion CMDs which are already buffered.<br>*"SetTriggerMotion"* | The monitoring applies only to motions sent after it. Start it before the motions. |
| `16#7C15` | `WARN_SAFE_REFERENCING_VELOCITY_REDUCED`<br>Motion velocity is reduced as Safe Referencing is required. | The robot moves slower until the safe referencing is done. Run [MC_SafeReferencingFB](FunctionBlocks-Additional-MC_SafeReferencingFB). |
| `16#7C16` | `WARN_SAFE_REFERENCING_ADDITIONAL_STEPS_REQUIRED`<br>Additional steps are required to complete the SafeReferencing. Check the MessageLog for further information. | The safe referencing needs more steps. The message log tells which. |

## Information

<a id="infos"></a>

Events reported for information, e.g. a change of the operation mode or a command that was
interrupted by the state of the robot.

| &nbsp;&nbsp;&nbsp;Code&nbsp;&nbsp;&nbsp;&nbsp; | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;Name and meaning&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|
| `16#FF` | `INFO_RESET_WARNINGS_BY_INTERNAL_CODE`<br>*Server:* Internal code used to reset warnings.<br>*all blocks* |
| `16#6001` | `INFO_LIFESIGN_TIMEOUT_TO_SMALL_AND_SET_TO_10MS`<br>*Client:* Lifesign smaller than lower limit. It has been increased to 10ms. |
| `16#6002` | `INFO_RECV_EXT_CART_POS_NOT_USABLE_WITH_RECV_CART_POS`<br>*Client:* ReceiveExtendedCartesianPosition cannot be used without ReceiveCartesianPos. RecCarPos is automatically activated. |
| `16#6003` | `INFO_RECV_EXT_JOINT_POS_NOT_USABLE_WITH_RECV_JOINT_POS`<br>*Client:* ReceiveExtendedJointPosition cannot be used without ReceiveJointPosition. RecJointPos is automatically activated. |
| `16#6014` | `INFO_SYNC_TOOL_DATA_DISABLED`<br>*Client:* Synchronization of tool data is disabled, and the data is different on the RC. Tool = "NUMBER" (Please Enter a valid SyncMode). |
| `16#6015` | `INFO_CHANGE_TOOL_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED`<br>*Client:* Change the Syncmode to Negative only works on Startup with PLC (TOOL). |
| `16#6020` | `INFO_SYNC_FRAME_DATA_DISABLED`<br>*Client:* Synchronization of frame data is disabled, and the data is different on the RC. Frame = "NUMBER" (Please Enter a valid SyncMode). |
| `16#6021` | `INFO_CHANGE_FRAME_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED`<br>*Client:* Change the Syncmode to Negative only works on Startup with PLC (FRAME). |
| `16#6026` | `INFO_SYNC_LOAD_DATA_DISABLED`<br>*Client:* Synchronization of load data is disabled, and the data is different on the RC. Load = "NUMBER" (Please Enter a valid SyncMode). |
| `16#6027` | `INFO_CHANGE_LOAD_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED`<br>*Client:* Change the Syncmode to Negative only works on Startup with PLC (LOAD). |
| `16#6032` | `INFO_SYNC_WORK_AREA_DISABLED`<br>*Client:* Synchronization of work area data is disabled, and the data is different on the RC. WorkArea = "NUMBER" (Please Enter a valid SyncMode). |
| `16#6033` | `INFO_CHANGE_WORK_AREA_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED`<br>*Client:* Change the Syncmode to Negative only works on Startup with PLC (WORKAREA). |
| `16#6036` | `INFO_SYNC_SWLIMIT_DISABLED`<br>*Client:* Synchronization of Software Limits data is disabled, and the data is different on the RC. |
| `16#6037` | `INFO_CHANGE_SWLIMITS_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED`<br>*Client:* Change the Syncmode to Negative only works on Startup with PLC (SW LIMITS). |
| `16#6040` | `INFO_SYNC_DEFAULT_DYNAMICS_DISABLED`<br>*Client:* Synchronization of default dynamics data is disabled, and the data is different on the RC. |
| `16#6041` | `INFO_CHANGE_DEFAULT_DYNAMICS_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED`<br>*Client:* Change the Syncmode to Negative only works on Startup with PLC (DEFAULT DYNAMICS). |
| `16#6044` | `INFO_SYNC_REFERENCE_DYNAMICS_DISABLED`<br>*Client:* Synchronization of reference dynamics data is disabled, and the data is different on the RC. |
| `16#6045` | `INFO_CHANGE_REFERENCE_DYNAMICS_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED`<br>*Client:* Change the Syncmode to Negative only works on Startup with PLC (REFERENCE DYNAMICS). |
| `16#6650` | `INFO_CONTINUOUS_UPDATE_NOT_POSSIBLE`<br>Continuous updating of parameters relevant to the execution context (e.g. ProcessingMode, SequenceFlag) is not possible. |
| `16#6651` | `INFO_CMD_BOUND_TO_INSTANCE_CONTINUOUS_MODE`<br>ommand is bound to instance on RC while executed in continuous processing mode. Reexecution is not possible before deactivating. |
| `16#6652` | `INFO_CMD_BOUND_TO_INSTANCE_TRIGGER_MODE`<br>Cmd bound to instance trigger mode.<br>*is bound to instance on RC while executed in trigger-based processing mode. Reexecution is not possible before deactivating* |
| `16#6A01` | `INFO_RA_DISABLED_BY_OPMODE_CHANGE`<br>*Server:* RA disabled due to operation mode change. |
| `16#6A02` | `INFO_OPERATION_MODE_CHANGED`<br>*Server:* Operation mode changed. |
| `16#6A03` | `INFO_SERVER_STATE_RESET_BY_CLIENT_REQUEST`<br>*Server:* The server state has been reset on client request. Client restart may be a cause. |
| `16#6A07` | `INFO_OVERRIDE_DECREASED_TO_PREVENT_EXEEDING_MONITORING_VELOCITY`<br>*Server:* The actual override has been decreased to not exceed a movement's monitoring velocity. |
| `16#6A13` | `INFO_EXCESSIVE_LOGGING`<br>*Server:* Excessive logging may degrade system performance. |
| `16#6C01` | `INFO_COLLISION_DETECTED`<br>*Server:* Collision detected.<br>*Motion commands* |
| `16#6C02` | `INFO_MOTION_ERROR`<br>*Server:* Error occurred during motion. Check the message buffer for more information.<br>*Motion commands* |
| `16#6C03` | `INFO_TARGET_POS_UNREACHABLE`<br>*Server:* Target position not reachable.<br>*Motion commands* |
| `16#6C04` | `INFO_SW_LIMITS_REACHED`<br>*Server:* Software limits reached.<br>*Motion commands* |
| `16#6C05` | `INFO_ABORT_BY_GROUP_STOP`<br>*Server:* Abortion of this command was requested by a GroupStop.<br>*All sequence related commands* |
| `16#6C06` | `INFO_ABORT_BY_MOTION_CMD`<br>*Server:* Abortion of this command was requested by another motion command.<br>*All sequence related commands* |
| `16#6C07` | `INFO_READ_SW_LIMITS`<br>*Server:* Reading the currently used software limits. Updated software limits are active after restart.<br>*"ReadRobotSWLimits"* |
| `16#6C08` | `INFO_FIRST_MOTION_REDUCED_VELOCITY`<br>*Server:* The first motion is executed with reduced velocity. |
| `16#6C09` | `INFO_NO_ACTIVE_SUBPROGRAM`<br>*Server:* No SubProgram was stopped because none was active.<br>*"StopSubprogram"* |
| `16#6C11` | `INFO_JOBID_NOT_RUNNING`<br>*Server:* A program for the supplied JobID is not running or does not exist.<br>*"StopSubprogram"* |
| `16#6C12` | `INFO_INSTANCEID_NOT_RUNNING`<br>*Server:* A program for the supplied InstanceID is not running or does not exist.<br>*"StopSubprogram"* |
| `16#6C13` | `INFO_WAITING_AT_BLEND_ZONE`<br>*Server:* The robot is waiting at the blending zone.<br>*Motion commands* |
| `16#6C14` | `INFO_JOG_INTERRUPTED_BY_GROUP_STOP`<br>*Server:* Jog motion was interrupted by GroupStop.<br>*"GroupJog"* |
| `16#6C15` | `INFO_JOG_INTERRUPTED_BY_RA_STATE`<br>*Server:* Jog motion was interrupted by RA sequence state INTERRUPTED.<br>*"GroupJog"* |
| `16#6C19` | `INFO_MANUAL_START_IGNORED_DURING_EMPTY_SEQ`<br>*Server:* Manual start is ignored when the sequence is empty.<br>*"EnableRobot"* |
| `16#6C70` | `INFO_SERVER_LOG_OLDEST_OVERWRITTEN`<br>Server log oldest overwritten. |
| `16#6D51` | `INFO_PARAM_INDEX_ZERO_NOT_WRITEABLE`<br>*Server:* Invalid parameter value - A value was given for index 0. Index 0 is not writeable. Remove the value or change the index.<br>*"WriteIntegers", "WriteReals", "WriteAnalogOutputs", "ReadDigitalInputs", "ReadDigitalOutputs", "ReadIntegers", "ReadReals"* |
| `16#6D52` | `INFO_PARAM_OUTPUT_BITMASK_INVALID_FOR_NON_ZERO_INDEX`<br>*Server:* Invalid parameter value OutputBitmask - No bitmask was given for a non zero index. Set the index to zero, or set a valid bitmask.<br>*"WriteDigitalOutputs"* |
| `16#6D53` | `INFO_PARAM_OUTPUT_BITMASK_INVALID_FOR_ZERO_INDEX`<br>*Server:* Invalid parameter value OutputBitmask - A bitmask was given for a zero index. Set the bitmask to zero, or set a non zero index.<br>*"WriteDigitalOutputs"* |
| `16#6D54` | `INFO_TRIGGER_PARAMETERS_NOT_USED`<br>Trigger parameters not used. |
| `16#6F01` | `INFO_CMD_INTERRUPTED_BY_RA_STATE`<br>*Server:* Command interrupted due to RA sequence state INTERRUPTED.<br>*All sequence related commands* |
| `16#6F02` | `INFO_CMD_INTERRUPTED_BY_RA_NOT_ENABLED`<br>*Server:* Command interrupted due to RA power state NOT_ENABLED.<br>*All sequence related commands* |
| `16#6F03` | `INFO_CMD_INTERRUPTED_BY_RA_SEQ_STATE_DURING_STEP_MODE`<br>*Server:* Command interrupted due to RA sequence state INTERRUPTED while single step mode is active.<br>*All sequence related commands* |
| `16#8FFF` | `INFO_INTERNAL_ERROR_DURING_CMD`<br>*Server:* An RC internal error occurred during execution of this command. Check the message log for additional information. |
