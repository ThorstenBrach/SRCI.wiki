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

| Code<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Meaning<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| `1` | `ERR_INVALID_STEP` | Invalid step. |
| `2` | `ERR_INVALID_LIBRARY_PARA` | Invalid library parameter. |
| `3` | `ERR_INVALID_AXES_GROUP_ID` | Invalid axes groups ID. |
| `5` | `ERR_FUNCTION_NOT_SUPPORTED` | Function is not supported. |
| `6` | `ERR_TIMEOUT_CMD` | Timeout during command execution. |
| `7` | `ERR_INVALID_PAR_CMD_SYNC_REACTION` | Invalid command parameter SyncReaction. |
| `8` | `ERR_INVALID_PAR_CMD` | Invalid command parameter - see log file for details (LogLevel Error). |
| `9` | `ERR_SYNC_STATE_PROHIBITS_COMMAND` | Synchronisation state prohibits command execution. |
| `10` | `ERR_SYNC_MODE_INVALID` | Synchronisation mode is invalid. |
| `11` | `ERR_LOADNO_UNAVAILABLE` | *Client:* Invalid parameter value - LoadNo not available on RC.<br><sub>blocks with "LoadNo"</sub> |
| `12` | `ERR_WORKAREANO_RANGE` | *Client:* Invalid parameter value - WorkAreaNo outside of the allowed range -1..254.<br><sub>blocks with "WorkAreaNo"</sub> |
| `13` | `ERR_WORKAREANO_UNAVAILABLE` | *Client:* Invalid parameter value - LoadNo not available on RC.<br><sub>blocks with "LoadNo"</sub> |
| `14` | `ERR_TRIGGERMODE_NOT_ALLOWED` | *Client:* Specified TriggerMode not allowed.<br><sub>blocks with "TriggerMode"</sub> |
| `15` | `ERR_FRAMECALCULATIONMODE_INVALID` | *Client:* Specified Frame calculation mode not valid.<br><sub>blocks with "FrameCalculationMode"</sub> |
| `16` | `ERR_SYNC_TOOL_COUNT_RC_HIGHER_THAN_PLC` | RC tool count higher than PLC tool count -&gt; Synchronization not possible. |
| `17` | `ERR_SYNC_LOAD_COUNT_RC_HIGHER_THAN_PLC` | RC load count higher than PLC load count -&gt; Synchronization not possible. |
| `18` | `ERR_SYNC_FRAME_COUNT_RC_HIGHER_THAN_PLC` | RC frame count higher than PLC frame count -&gt; Synchronization not possible. |
| `19` | `ERR_SYNC_WORKAREA_COUNT_RC_HIGHER_THAN_PLC` | RC workarea count higher than PLC workarea count -&gt; Synchronization not possible. |
| `16#A1` | `ERR_TELEGRAM_CONTROL_MISMATCH_TELEGRAM_STATE_0xA1` | Telegram control does not match the telegram state. |
| `16#A2` | `ERR_INIT_LOST_UNKNOWN_0xA2` | Initialization lost for unknown reason. See message log after reinitializing. |
| `16#A3` | `ERR_TELEGRAM_LENGTH_MISMATCH_0xA3` | Telegram length does not match the length provided in the communication interface. |
| `16#A4` | `ERR_SRCI_MAJOR_VERSION_INCOMPATIBLE_0xA4` | Incompatible major SRCI version. |
| `16#A5` | `ERR_LIFESIGN_TIMEOUT_0xA5` | Lifesign timeout. |
| `16#A6` | `ERR_CYCLIC_DATA_TOO_LARGE_0xA6` | The selected optional cyclic data does not fit in the given telegram size. |
| `16#A7` | `ERR_INTERFACE_WAS_RESET_AFTER_INIT_0xA7` | The robot interface was reset after being initialized. |
| `16#A8` | `ERR_TELEGRAM_SEQ_TIMEOUT_0xA8` | Telegram sequence timeout. |
| `16#A9` | `ERR_TELEGRAM_NO_CHANGED_AFTER_INIT_0xA9` | The telegram number changed after initialization. |
| `16#AA` | `ERR_AXESGROUP_ID_INVALID_0xAA` | Invalid AxesGroupID. |
| `16#AB` | `ERR_TELEGRAM_NUMBER_INVALID_0xAB` | Telegram number is invalid. E.g. TwoSequences is only activated in one direction. |
| `16#AC` | `ERR_TELEGRAM_NUMBER_NOT_SUPPORTED_0xAC` | Telegram Number is not supported. |
| `16#AD` | `ERR_SERVER_CONNECTION_LOST_0xAD` | *Server:* Connection to the communication partner was lost. |

## Communication and initialization

<a id="communication"></a>

Problems of the cyclic telegram exchange: connection, telegram length, LifeSign, telegram sequence
and version. They are reported by the RobotTask and stop all commands. When the cause is removed,
connect again with a new rising edge of `Enable` of the RobotTask (see [RobotTask and
initialization](Concepts-RobotTask#when-the-connection-is-lost)). Codes `16#A1` … `16#AD` in the table above have the same
meaning as `16#80A1` … `16#80AD`.

| Code<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Meaning<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| `16#8001` | `ERR_WRONG_TELEGRAM_STATE` | *Client:* Wrong Telegram State (Two Sequences not in both directions active). |
| `16#8002` | `ERR_ACYCLIC_AREA_TO_SMALL_PLC_TO_ROB` | *Client:* Acyclic area client to server too small. |
| `16#8003` | `ERR_ACYCLIC_AREA_TO_SMALL_ROB_TO_PLC` | *Client:* Acyclic area server to client too small. |
| `16#8004` | `ERR_LIFESIGN_TIMEOUT_0x8004` | Lifesign timeout. |
| `16#8004` | `ERR_LIFESIGN_TIMEOUT_0x8005` | *Client:* Lifesign timeout. |
| `16#8005` | `ERR_TELEGRAM_SEQ_TIMEOUT_0x8005` | *Client:* Telegram sequence timeout. |
| `16#8007` | `ERR_AXESGROUP_INVALID` | *Client:* Assigned AxesGroup not valid. |
| `16#8008` | `ERR_PERIPHERY_INVALID` | *Client:* Assigned periphery not valid. |
| `16#8009` | `ERR_INVALID_ROBOT_STATE` | *Client:* Invalid state of the robot (more than 1 CMD active). |
| `16#8013` | `ERR_TELEGRAM_NUMBER_CHANGED_AFTER_INIT` | *Client:* Telegram Number changed after initialization. Reinitialize by disabling and enabling the RobotTask. |
| `16#80A1` | `ERR_TELEGRAM_CONTROL_MISMATCH_TELEGRAM_STATE_0x80A1` | *Client:* Telegram control does not match the telegram state. |
| `16#80A2` | `ERR_INIT_LOST_UNKNOWN_0x80A2` | *Client:* Initialization lost for unknown reason. See message log after reinitializing. |
| `16#80A3` | `ERR_TELEGRAM_LENGTH_MISMATCH_0x80A3` | *Client:* Telegram length does not match the length provided in the communication interface, or the communication interface is too small. |
| `16#80A4` | `ERR_SRCI_MAJOR_VERSION_INCOMPATIBLE_0x80A4` | *Client:* Incompatible major SRCI version. |
| `16#80A5` | `ERR_LIFESIGN_TIMEOUT_0x80A5` | *Client:* Lifesign timeout. |
| `16#80A6` | `ERR_CYCLIC_DATA_TOO_LARGE_0x80A6` | *Client:* The selected optional cyclic data does not fit in the given telegram size. |
| `16#80A7` | `ERR_INTERFACE_WAS_RESET_AFTER_INIT_0x80A7` | *Client:* The robot interface was reset after being initialized. |
| `16#80A8` | `ERR_TELEGRAM_SEQ_TIMEOUT_0x80A8` | Telegram seq timeout. |
| `16#80A8` | `ERR_TELEGRAM_SEQ_TIMEOUT_0x80A8_0x80A8` | *Client:* Telegram sequence timeout. |
| `16#80A9` | `ERR_TELEGRAM_NO_CHANGED_AFTER_INIT_0x80A9` | *Client:* The telegram number changed after initialization. |
| `16#80AA` | `ERR_AXESGROUP_ID_INVALID_0x80AA` | *Client:* Error: Invalid AxesGroupID. |
| `16#80AB` | `ERR_TELEGRAM_NUMBER_INVALID_0x80AB` | *Client:* Telegram number is invalid. E.g. TwoSequences is only activated in one direction. |
| `16#80AC` | `ERR_TELEGRAM_NUMBER_NOT_SUPPORTED_0x80AC` | *Client:* Telegram Number is not supported. |
| `16#8A01` | `ERR_ACR_REGISER_IS_FULL` | *Server:* The ACR is full. RA is disabled. |
| `16#8A02` | `ERR_MANDATORY_CMD_STOPPED` | *Server:* The execution of a mandatory command has been stopped. Exchange config must run for the system to run. |
| `16#8A03` | `ERR_INCONSISTENT_DATA_RECEIVED` | *Server:* Inconsistent data received. Make sure the complete telegram data is sent to RC in one frame. |
| `16#8AAD` | `ERR_CONNECTION_LOST` | *Client:* Connection to the communication partner was lost. |
| `16#9001` | `ERR_FATAL_ERROR_REINIT_REQUIRED` | *Client:* Fatal Error occurred. Reinitialization of Robot_Task is required. |

## Parameter checks of the library

<a id="parameters"></a>

The library checks the parameters of a command before it sends it. The robot never sees such a
command; correct the parameter named in the message and start the block again.

| Code<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Meaning<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| `16#8401` | `ERR_VELOCITY_INVALID` | *Client:* Specified Velocity not valid.<br><sub>blocks with "Velocity"</sub> |
| `16#8402` | `ERR_ACCELERATION_INVALID` | *Client:* Specified Acceleration not valid.<br><sub>blocks with "Acceleration"</sub> |
| `16#8403` | `ERR_DECELERATION_INVALID` | *Client:* Specified Deceleration not valid.<br><sub>blocks with "Deceleration"</sub> |
| `16#8404` | `ERR_JERK_INVALID` | *Client:* Specified Jerk not valid.<br><sub>blocks with "Jerk"</sub> |
| `16#8405` | `ERR_CONFIGMODE_ELBOW_INVALID` | *Client:* Invalid parameter value - ConfigMode Elbow.<br><sub>blocks with "ConfigMode"</sub> |
| `16#8406` | `ERR_CONFIGMODE_SHOULDER_INVALID` | *Client:* Invalid parameter value - ConfigMode Shoulder.<br><sub>blocks with "ConfigMode"</sub> |
| `16#8407` | `ERR_CONFIGMODE_WRIST_INVALID` | *Client:* Invalid parameter value - ConfigMode Wrist.<br><sub>blocks with "ConfigMode"</sub> |
| `16#8409` | `ERR_TRAJECTORYMODE_INVALID` | *Client:* Invalid parameter value - TrajectoryMode.<br><sub>blocks with "TrajectoryMode"</sub> |
| `16#8410` | `ERR_OVERRIDE_INVALID` | *Client:* Invalid parameter value - Override.<br><sub>blocks with "Override"</sub> |
| `16#8411` | `ERR_ABORTINGMODE_INVALID` | *Client:* Invalid parameter value - AbortingMode. Only 0: Buffer / 1: Abort are valid.<br><sub>blocks with "AbortingMode"</sub> |
| `16#8412` | `ERR_TOOLNO_RANGE` | *Client:* Invalid parameter value - ToolNo outside of the allowed range -1..254.<br><sub>blocks with "ToolNo"</sub> |
| `16#8413` | `ERR_TOOLNO_UNAVAILABLE` | *Client:* Invalid parameter value - ToolNo not available on RC.<br><sub>blocks with "ToolNo"</sub> |
| `16#8414` | `ERR_FRAMENO_RANGE` | *Client:* Invalid parameter value - FrameNo outside of the allowed range -1..254.<br><sub>blocks with "FrameNo"</sub> |
| `16#8415` | `ERR_FRAMENO_UNAVAILABLE` | *Client:* Invalid parameter value - FrameNo not available on RC.<br><sub>blocks with "FrameNo"</sub> |
| `16#8416` | `ERR_ACYCLICDATA_TOO_LARGE` | *Client:* The array specified for AcyclicData exceeds the supported maximum length of 190 bytes.<br><sub>"CallSubprogram"</sub> |
| `16#8417` | `ERR_RETURNACYCLICDATA_TRUNCATED` | *Client:* The array length specified for ReturnAcyclicData is not sufficient for the returned data. The data has been truncated.<br><sub>"CallSubprogram"</sub> |
| `16#8418` | `ERR_LOADNO_RANGE` | *Client:* Invalid parameter value - LoadNo outside of the allowed range -1..254.<br><sub>all blocks</sub> |
| `16#8419` | `ERR_EXPORTMODE_NOT_EXIST` | Invalid parameter value - the requested ExportMode does not exist. |
| `16#8420` | `ERR_EXPORTNAME_NOT_EXIST` | Invalid parameter value - the requested ExportName does not exist. |
| `16#8421` | `ERR_EXPORTNAME_ALREADY_EXISTS` | The given ExportName is already exist. |
| `16#8422` | `ERR_DATALOG_NO_MEMORY_LEFT` | No memory is left for data log. |
| `16#8425` | `ERR_DATALOG_ERROR_OCCURRED` | An Error occurred during data loging . Message encludes Error ID. |

## Processing mode, sequences and triggers

<a id="processing"></a>

The combination of `ProcessingMode`, `SequenceFlag`, `EmitterID` and `ListenerID` does not fit, or
the block was used while the interface was not ready. See [Function block
behavior](Concepts-FunctionBlockBehavior), [Sequences](Concepts-Sequences) and
[Triggers](Concepts-Triggers).

| Code<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Meaning<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| `16#8601` | `ERR_INTERNAL_UNDEFINED_STEP` | Internal System Error "Undefined Step". |
| `16#8602` | `ERR_PROCESSINGMODE_NOT_DEFINED` | *Client:* Specified ProcessingMode not defined.<br><sub>blocks with "ProcessingMode"</sub> |
| `16#8603` | `ERR_PROCESSINGMODE_NOT_ALLOWED` | *Client:* Specified ProcessingMode not allowed.<br><sub>blocks with "ProcessingMode"</sub> |
| `16#8604` | `ERR_EMITTERID_NOT_ALLOWED` | *Client:* Specified Emitter ID not allowed.<br><sub>blocks with "EmitterID"</sub> |
| `16#8605` | `ERR_LISTENERID_NOT_ALLOWED` | *Client:* Specified Listener ID not allowed.<br><sub>blocks with "ListenerID"</sub> |
| `16#8609` | `ERR_PROCSEQFLAG_CHANGED` | *Client:* ProcessingMode or SequenceFlag changed during execution.<br><sub>blocks with "ProcessingMode" or "SequenceFlag"</sub> |
| `16#8610` | `ERR_PRIORITY_TOO_LOW` | Specified priority to high. |
| `16#8611` | `ERR_PRIORITY_TOO_HIGH` | Specified priority to low. |
| `16#8612` | `ERR_COMMANDS_NOT_ENABLED` | *Client:* Commands are not Enabled (First Robot must be initialized).<br><sub>all blocks</sub> |
| `16#8613` | `ERR_ROBOT_ERROR_NO_ID` | *Client:* Error received from robot without error ID.<br><sub>all blocks</sub> |
| `16#8614` | `ERR_AXESGROUP_CHANGED` | *Client:* AxesGroup changed during execution.<br><sub>all blocks</sub> |
| `16#8615` | `ERR_INTERNAL_ERROR_WITHOUT_ID` | Internal System Error "Error without Error ID. |
| `16#8616` | `ERR_SEQFLAG_NOT_ALLOWED` | *Client:* Specified SEQ Flag not allowed.<br><sub>blocks with "SequenceFlag"</sub> |
| `16#8617` | `ERR_AXESGROUP_CLEARED` | *Client:* AxesGroup cleared during execution.<br><sub>all blocks</sub> |
| `16#8618` | `ERR_NO_FREE_ACR_ENTRY` | *Client:* No free ACR entry available.<br><sub>all blocks</sub> |
| `16#8625` | `ERR_SEQFLAG_INVALID_IN_PROC_MODE` | *Client:* Sequence flag must be 0 in the selected ProcessingMode.<br><sub>blocks with "ProcessingMode" or "SequenceFlag"</sub> |
| `16#8626` | `ERR_LISTENERID_MUST_BE_GREATER_THAN_ZERO` | *Client:* Specified Listener ID must be &gt; 0 for selected trigger based ProcessingMode.<br><sub>blocks with "ListenerID"</sub> |
| `16#8627` | `ERR_EMITTERID_MUST_BE_ZERO` | *Client:* Specified Emitter ID must be 0.<br><sub>blocks with "EmitterID"</sub> |
| `16#8635` | `ERR_LISTENERID_MUST_BE_POSITIVE` | *Client:* Specified Listener ID must be a positive value (&gt;= 0).<br><sub>blocks with "ListenerID"</sub> |

## State of the robot

<a id="state"></a>

The robot controller refused the command because of its current state: drives off, an error
pending, the wrong operation mode, the robot off its path, a position it cannot reach. Bring the
robot into the required state and repeat the command.

| Code<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Meaning<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| `16#8C01` | `ERROR_CONTINUE_NOT_POSSIBLE_BY_NOT_ENABLED` | *Server:* Continue not possible - robot is not enabled.<br><sub>"GroupContinue"</sub> |
| `16#8C02` | `ERROR_CONTINUE_NOT_POSSIBLE_BY_NOT_IN_PRIMARY_POS` | *Server:* Continue not possible - robot is not inPrimaryPosition.<br><sub>"GroupContinue"</sub> |
| `16#8C03` | `ERR_ROBOT_DISABLED` | *Server:* Robot disabled.<br><sub>"EnableRobot"</sub> |
| `16#8C04` | `ERR_ROBOT_DISABLED_BY_ERROR` | *Server:* Robot disabled due to an error.<br><sub>"EnableRobot"</sub> |
| `16#8C05` | `ERR_MANDATORY_CMDS_MISSING` | *Server:* Not all mandatory commands have been called yet.<br><sub>"EnableRobot"</sub> |
| `16#8C06` | `ERR_RI_NOT_SYNCHRONIZED` | *Server:* RI state is NOT_SYNCHRONIZED and the respective syncReaction denies enabling in this state.<br><sub>"EnableRobot"</sub> |
| `16#8C07` | `ERR_LIMIT_EXCEEDED_RETURN_POS` | *Server:* Limit exceeded. Move closer to return position.<br><sub>"ReturnToPrimary"</sub> |
| `16#8C08` | `ERR_SET_OPMODE_T1EXT_REQUIRED` | *Server:* Invalid parameter value - Must switch to T1Ext when changing between AutoExt and T2Ext.<br><sub>"SetOperationMode"</sub> |
| `16#8C09` | `ERR_WRITE_DYNAMIC_FRAME` | *Server:* Cannot write to a dynamic frame (frame used by e.g. conveyor tracking).<br><sub>"WriteFrameData"</sub> |
| `16#8C10` | `ERR_CONTINUE_NOT_POSSIBLE_BY_MANUAL_MODE` | *Server:* Continue not possible in manual operation mode.<br><sub>"GroupContinue"</sub> |
| `16#8C12` | `ERR_FRAME_REFERENCING_INVALID` | *Server:* It is not allowed to reference a frame which already references another frame.<br><sub>"WriteFrame"</sub> |
| `16#8C13` | `ERR_FRAME_INVALID` | *Server:* The referenced Frame is invalid, dynamic (frame used by e.g. conveyor tracking) or does not exist.<br><sub>"WriteFrame"</sub> |
| `16#8C14` | `ERR_TOOLID_DIFFERS_TARGET` | *Server:* Currently used tool ID differs from the tool ID of the target position.<br><sub>"ReturnToPrimary"</sub> |
| `16#8C15` | `ERR_WRITE_FRAME_DURING_MOVE` | *Server:* Writing a Frame during an active movement is not supported by this RC.<br><sub>"WriteFrame"</sub> |
| `16#8C16` | `ERR_WRITE_TOOL_DURING_MOVE` | *Server:* Writing a Tool during an active movement is not supported by this RC.<br><sub>"WriteToolData"</sub> |
| `16#8C17` | `ERR_WRITE_LOAD_DURING_MOVE` | *Server:* Writing a Load during an active movement is not supported by this RC.<br><sub>"WriteLoadData"</sub> |
| `16#8C20` | `ERR_MANUAL_STEP_NOT_ALLOWED` | *Server:* ManualStep is not allowed in Automatic External.<br><sub>"EnableRobot"</sub> |
| `16#8C21` | `ERR_MANUAL_STEP_ONLY_IN_STEP_MODE_ALLOWED` | *Server:* ManualStep is only allowed when StepMode is active.<br><sub>"EnableRobot"</sub> |
| `16#8C22` | `ERR_TOOLDATA_DIFFERS` | *Server:* The current ToolData has changed and differs from the one when the primary position was left. Returning is not possible.<br><sub>"ReturnToPrimary"</sub> |
| `16#8C23` | `ERR_LOADDATA_DIFFERS` | *Server:* The current LoadData has changed and differs from the one when the primary position was left. Returning is not possible.<br><sub>"ReturnToPrimary"</sub> |
| `16#8C24` | `ERR_FRAMEDATA_DIFFERS` | *Server:* The current FrameData has changed and differs from the one when the primary position was left. Returning is not possible.<br><sub>"ReturnToPrimary"</sub> |
| `16#8C25` | `ERR_REF_FRAMEDATA_CHANGED` | *Server:* The current reference FrameData has changed and differs from the one when the primary position was left. Returning is not possible.<br><sub>"ReturnToPrimary"</sub> |
| `16#8C26` | `ERR_TOOLNO_DIFFERS_TARGET` | *Server:* The ToolNo differs from the one in the return position. Returning is not possible.<br><sub>"ReturnToPrimary"</sub> |
| `16#8C27` | `ERR_FRAMENO_DIFFERS_TARGET` | *Server:* The FrameNo differs from the one in the return position. Returning is not possible.<br><sub>"ReturnToPrimary"</sub> |
| `16#8C28` | `ERR_CONTINUE_WHILE_STOPPING` | *Server:* Continue is not possible while the Robot is interrupting or stopping.<br><sub>"GroupContinue"</sub> |
| `16#8C29` | `ERR_SOFTWARE_LIMITS_FOR_NON_EXISTING_AXIS` | *Server:* Software limits could not be set because values were specified for non-existing axes.<br><sub>"WriteSWLimits"</sub> |
| `16#8C30` | `ERR_RI_NOT_SYNCHRONIZED_CONTINUE_DENIED` | *Server:* RI state is NOT_SYNCHRONIZED and the respective syncReaction denies continue in this state.<br><sub>"GroupContinue"</sub> |
| `16#8C31` | `ERR_ENABLE_SWITCH_REQUIRED` | *Server:* Enable switch must be active to enable the robot.<br><sub>"EnableRobot"</sub> |
| `16#8C32` | `ERR_MANUAL_STEP_WHILE_DISABLED` | *Server:* Manual step sent while robot not enabled.<br><sub>"EnableRobot"</sub> |
| `16#8C33` | `ERR_JOG_NOT_ALLOWED_DURING_MOVE` | *Server:* Jog not possible during active movement.<br><sub>"GroupJog"</sub> |
| `16#8C34` | `ERR_TARGET_POS_FOR_NON_EXISTING_AXIS` | *Server:* Target position was commanded for an external axis which does not exist.<br><sub>All move commands</sub> |
| `16#8C35` | `ERR_JOG_AXIS_NOT_EXIST` | *Server:* Jog of axis is not possible. Axis does not exist.<br><sub>"GroupJog"</sub> |
| `16#8C36` | `ERR_INC_JOG_ONE_AXIS_ONLY` | *Server:* Incremental jog is only possible in one axis of rotation.<br><sub>"GroupJog"</sub> |
| `16#8C37` | `ERR_JOBID_NOT_EXIST` | *Server:* A program for the supplied JobID does not exist.<br><sub>"CallSubprogram", "StopSubprogram"</sub> |
| `16#8C38` | `ERR_ONLY_ALLOWED_IN_SEQ_BUFFER` | *Server:* A program including motion commands is only allowed to be executed in a sequence buffer.<br><sub>"CallSubprogram"</sub> |
| `16#8C39` | `ERR_JOB_ALREADY_RUNNING` | *Server:* A program with the same number is already running. Multiple instances are not supported.<br><sub>"CallSubprogram"</sub> |
| `16#8C42` | `ERR_JOBID_CHANGE_PM3_NOT_ALLOWED` | *Server:* Changing the JobID in PM 3 during runtime of this CMD is not supported.<br><sub>"CallSubprogram"</sub> |
| `16#8C43` | `ERR_CONTINUE_DURING_STOPPING` | *Server:* Continue is not possible while the robot is stopping due to GroupInterrupt, GroupStop, SetSequence, or GroupJog.<br><sub>"GroupContinue"</sub> |
| `16#8C52` | `ERR_JOG_STOPPED_BY_ENABLE_RELEASED` | *Server:* GroupJog motion was stopped due to the release of the enable switch.<br><sub>"GroupJog"</sub> |
| `16#8C53` | `ERR_SWLIMITS_NOT_ALLOWED_ROBOT_IS_OUTSIDE` | *Server:* Setting the limits is not possible because the current robot position is currently outside of those limits.<br><sub>"WriteSWLimits"</sub> |
| `16#8C54` | `ERR_SWLIMITS_NOT_ALLOWED_DURING_MOVE` | *Server:* Setting the limits is not possible while a motion is active.<br><sub>"WriteSWLimits"</sub> |
| `16#8C55` | `ERR_POSITION_NOT_REACHABLE` | Position not reachable. |
| `16#8C56` | `ERR_OPMODE_CHANGE_NOT_POSSIBLE_BY_PLC` | *Server:* Change of operation mode by the PLC not possible. The RC must be in an "External" operation mode.<br><sub>"SetOperationMode"</sub> |
| `16#8C57` | `ERR_AUXPOINT_IDENTICAL_WITH_OTHER_POS` | *Server:* Auxpoint must not be identical to start or end position of the motion.<br><sub>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</sub> |
| `16#8C58` | `ERR_AUXPOINT_INVALID` | *Server:* Auxpoint invalid.<br><sub>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</sub> |
| `16#8C59` | `ERR_CALC_NOT_POSSIBLE_BY_POS` | *Server:* Supplied positions must not be identical or at a larger distance apart.<br><sub>"CalculateTool", "CalculateFrame"</sub> |
| `16#8C60` | `ERR_CALC_NOT_POSSIBLE_BY_PARA` | *Server:* Calculation not possible with the given parameters.<br><sub>"CalculateTool", "CalculateFrame"</sub> |
| `16#8C61` | `ERR_CALC_NOT_POSSIBLE_BY_POS_ON_LINE` | *Server:* Positions must not be on one line.<br><sub>"CalculateTool", "CalculateFrame"</sub> |
| `16#8C62` | `ERR_INV_KINEMATIC_NO_SOLUTION` | *Server:* No solution found for the given CartesianPosition.<br><sub>"CalculateInverseKinematic"</sub> |
| `16#8C63` | `ERR_INV_KINEMATIC_SOLUTION_OUTSIDE_SWLIMITS` | *Server:* Solution is outside of the hardware limits.<br><sub>"CalculateInverseKinematic", "CalculateForwardKinematic"</sub> |
| `16#8C64` | `ERR_PARAM_WRITE_PROTECTED` | *Server:* The selected parameter is write protected and can thus not be changed.<br><sub>"WriteSystemVariable"</sub> |
| `16#8C65` | `ERR_POS_INDEX_OUT_OF_RANGE` | *Server:* Number of received positions exceeds the maximum expected number (index out of range).<br><sub>"CalculateTool", "CalculateFrame"</sub> |
| `16#8C66` | `ERR_POS_INDEX_MISMATCH` | *Server:* Number of received positions does not correspond to the required number for the selected mode.<br><sub>"CalculateTool", "CalculateFrame"</sub> |
| `16#8C67` | `ERR_MAXIMUM_DISTANCE_EXCEEDED` | The defined MaximumDistance to the given target JointPosition has been exceeded. Move closer to the target or increase the MaximumDistance. |
| `16#8C68` | `ERR_INVALID_SAFEREFERENCE_POSITION` | The given JointPosition does not match the RAs safe referencing position. |
| `16#8C69` | `ERR_SAFETY_SENSOR_NOT_TRIGGERED` | The safety sensor did not trigger. |
| `16#8C70` | `ERR_RESTART_WHILE_ROBOT_MOVING` | Restart is only possible if the robot is not moving. |
| `16#8C71` | `ERR_UNSUPPORTED_COMBINED_JOG` | Simultaneous rotational and translational jog is not supported. |
| `16#8C72` | `ERR_GROUPRESET_PENDING_MESSAGES` | GroupReset not possible, as not all messages were transmitted yet. |

## Invalid parameter values (robot)

<a id="invalid-values"></a>

The robot controller checked a value and found it outside its range. The ranges depend on the
robot; its documentation tells the allowed values.

| Code<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Meaning<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| `16#8D01` | `ERR_INVALID_PARAM_ACCELERATION_RATE` | *Server:* Invalid parameter value - AccelerationRate.<br><sub>blocks with "AccelerationRate"</sub> |
| `16#8D03` | `ERR_INVALID_PARAM_BLENDING_MODE` | *Server:* Invalid parameter value - BlendingMode.<br><sub>blocks with "BlendingMode"</sub> |
| `16#8D04` | `ERR_INVALID_PARAM_BLENDING_PARA` | *Server:* Invalid parameter value - BlendingParameter.<br><sub>blocks with "BlendingParameter"</sub> |
| `16#8D05` | `ERR_INVALID_PARAM_CONFIGMODE_ELBOW` | *Server:* Invalid parameter value - ConfigMode Elbow.<br><sub>blocks with "ConfigMode"</sub> |
| `16#8D06` | `ERR_INVALID_PARAM_DECELERATION_RATE` | *Server:* Invalid parameter value - DecelerationRate.<br><sub>blocks with "DecelerationRate"</sub> |
| `16#8D07` | `ERR_INVALID_PARAM_VALUE_ZERO` | *Server:* Invalid parameter value - No value greater than zero.<br><sub>"WriteDefaultDynamics", "WriteReferenceDynamics"</sub> |
| `16#8D08` | `ERR_INVALID_PARAM_FRAMENO` | *Server:* Invalid parameter value - FrameNo.<br><sub>blocks with "FrameNo"</sub> |
| `16#8D09` | `ERR_INVALID_PARAM_INC_ROTATION` | *Server:* Invalid parameter value - IncrementalRotation.<br><sub>"GroupJog"</sub> |
| `16#8D10` | `ERR_INVALID_PARAM_INC_TRANSLATION` | *Server:* Invalid parameter value - IncrementalTranslation.<br><sub>"GroupJog"</sub> |
| `16#8D11` | `ERR_INVALID_PARAM_JERK_RATE` | *Server:* Invalid parameter value - JerkRate.<br><sub>blocks with "JerkRate"</sub> |
| `16#8D12` | `ERR_INVALID_PARAM_JOG_POS_AND_JOG_NEG` | *Server:* Invalid parameter value - Control Positive and negative jog direction was active at the same time.<br><sub>"GroupJog"</sub> |
| `16#8D13` | `ERR_INVALID_PARAM_JOINT_POS` | *Server:* Invalid parameter value - JointPosition.<br><sub>blocks with "JointPosition"</sub> |
| `16#8D14` | `ERR_INVALID_PARAM_LIFE_SIGN_TIMEOUT` | *Server:* Invalid parameter value - LifesignTimeout.<br><sub>"ExchangeConfiguration"</sub> |
| `16#8D15` | `ERR_INVALID_PARAM_SWLIMITS` | *Server:* Invalid parameter value - SoftwareLimits all values must not be zero.<br><sub>"WriteRobotSWLimits"</sub> |
| `16#8D16` | `ERR_INVALID_PARAM_LIMITVALUES` | *Server:* Invalid parameter value - LimitValues.<br><sub>"WriteRobotSWLimits"</sub> |
| `16#8D17` | `ERR_INVALID_PARAM_LOADNO` | *Server:* Invalid parameter value - LoadNo.<br><sub>blocks with "LoadNo"</sub> |
| `16#8D18` | `ERR_INVALID_PARAM_LOG_LEVEL` | *Server:* Invalid parameter value - LogLevel.<br><sub>"ExchangeConfiguration"</sub> |
| `16#8D21` | `ERR_INVALID_PARAM_MODE` | *Server:* Invalid parameter value - Mode.<br><sub>blocks with "Mode"</sub> |
| `16#8D22` | `ERR_INVALID_PARAM_ORI_MODE` | *Server:* Invalid parameter value - OriMode.<br><sub>blocks with "OriMode"</sub> |
| `16#8D23` | `ERR_INVALID_PARAM_OVERRIDE` | *Server:* Invalid parameter value - Override.<br><sub>blocks with "Override"</sub> |
| `16#8D24` | `ERR_INVALID_PARAM_POSITION` | *Server:* Invalid parameter value - Position.<br><sub>blocks with "Position"</sub> |
| `16#8D25` | `ERR_INVALID_PARAM_REF_DYNAMICS_LESS_THAN_ZERO` | *Server:* Invalid parameter value - ReferenceDynamics all values less than zero.<br><sub>"WriteReferenceDynamics"</sub> |
| `16#8D26` | `ERR_INVALID_PARAM_ACCELERATION` | *Server:* Invalid parameter value - Acceleration.<br><sub>blocks with "Acceleration"</sub> |
| `16#8D27` | `ERR_INVALID_PARAM_DECELERATION` | *Server:* Invalid parameter value - Deceleration.<br><sub>blocks with "Deceleration"</sub> |
| `16#8D28` | `ERR_INVALID_PARAM_JERK` | *Server:* Invalid parameter value - Jerk.<br><sub>blocks with "Jerk"</sub> |
| `16#8D29` | `ERR_INVALID_PARAM_VELOCITY` | *Server:* Invalid parameter value - Velocity.<br><sub>blocks with "Velocity"</sub> |
| `16#8D30` | `ERR_INVALID_PARAM_RETURN_MODE` | *Server:* Invalid parameter value - ReturnMode.<br><sub>"ReturnToPrimary"</sub> |
| `16#8D31` | `ERR_INVALID_PARAM_TARGET_SEQUENCE` | *Server:* Invalid parameter value - TargetSequence.<br><sub>"SetSequence"</sub> |
| `16#8D32` | `ERR_INVALID_PARAM_OPERATION_MODE` | *Server:* Invalid parameter value - OperationMode.<br><sub>"SetOperationMode"</sub> |
| `16#8D33` | `ERR_INVALID_PARAM_SYNC_REACTION` | *Server:* Invalid parameter value - SyncReaction.<br><sub>"LRob_ExchangeConfiguration"</sub> |
| `16#8D34` | `ERR_INVALID_PARAM_TIME` | *Server:* Invalid parameter value - Time.<br><sub>blocks with "Time"</sub> |
| `16#8D35` | `ERR_INVALID_PARAM_TOOLNO` | *Server:* Invalid parameter value - ToolNo.<br><sub>blocks with "ToolNo"</sub> |
| `16#8D36` | `ERR_INVALID_PARAM_TRAJECTORY_MODE` | *Server:* Invalid parameter value - TrajectoryMode.<br><sub>"ReturnToPrimary"</sub> |
| `16#8D37` | `ERR_INVALID_PARAM_TURN_MODE` | *Server:* Invalid parameter value - TurnMode.<br><sub>blocks with "TurnMode"</sub> |
| `16#8D38` | `ERR_INVALID_PARAM_VELOCITY_MODE` | *Server:* Invalid parameter value - VelocityRate.<br><sub>blocks with "VelocityRate"</sub> |
| `16#8D39` | `ERR_INVALID_PARAM_WAIT_FOR_NR_OF_CMD` | *Server:* Invalid parameter value - WaitForNrOfCmd.<br><sub>"LRob_ExchangeConfiguration"</sub> |
| `16#8D40` | `ERR_INVALID_PARAM_CONFIG_MODE_SHOULDER` | *Server:* Invalid parameter value - ConfigMode Shoulder.<br><sub>blocks with "ConfigMode"</sub> |
| `16#8D41` | `ERR_INVALID_PARAM_CONFIG_MODE_WRIST` | *Server:* Invalid parameter value - ConfigMode Wrist.<br><sub>blocks with "ConfigMode"</sub> |
| `16#8D42` | `ERR_INVALID_PARAM_STEP_MODE` | *Server:* Invalid parameter value - StepMode.<br><sub>blocks with "StepMode"</sub> |
| `16#8D43` | `ERR_STEP_MODE_NOT_VALID` | *Server:* The supplied StopMode is not valid. Use 0, 1, or 2.<br><sub>"StopSubprogram"</sub> |
| `16#8D44` | `ERR_STOP_MODE_2_TARGETID_NEG1` | *Server:* When StopMode 2: (Stop all subprograms) is selected, the TargetID must be -1.<br><sub>"StopSubprogram"</sub> |
| `16#8D45` | `ERR_STOP_MODE_0_TARGETID_NOT_NEG1` | *Server:* When StopMode 0: (Stop via JobID) is selected, the TargetID must NOT be -1.<br><sub>"StopSubprogram"</sub> |
| `16#8D46` | `ERR_STOP_MODE_1_TARGETID_NOT_NEG1` | *Server:* When StopMode 1: (Stop via InstanceID) is selected, the TargetID must NOT be -1.<br><sub>"StopSubprogram"</sub> |
| `16#8D47` | `ERR_INVALID_PARAM_INDEX_OUT_OF_RANGE` | *Server:* Invalid parameter value - Index out of range.<br><sub>all blocks</sub> |
| `16#8D48` | `ERR_INVALID_PARAM_SAME_INDEX_MULTIPLE_TIMES` | *Server:* Invalid parameter value - Same index was used multiple times.<br><sub>"WriteDigitalOutputs", "WriteIntegers", "WriteReals", "WriteAnalogOutputs", "ReadDigitalInputs", "ReadDigitalOutputs", "ReadIntegers", "ReadReals"</sub> |
| `16#8D49` | `ERR_INVALID_PARAM_MASS_EXCEEDS_PAYLOAD` | *Server:* Invalid parameter value - Specified mass greater than the maximum RA payload.<br><sub>"WriteLoad"</sub> |
| `16#8D50` | `ERR_INVALID_PARAM_AT_LEAST_ONE_INDEX_REQUIRED` | *Server:* Invalid parameter value - At least one index must not be 0 and result in a read/write operation.<br><sub>"WriteDigitalOutputs", "WriteIntegers", "WriteReals", "WriteAnalogOutputs", "ReadDigitalInputs", "ReadDigitalOutputs", "ReadIntegers", "ReadReals"</sub> |
| `16#8D51` | `ERR_INVALID_PARAM_MESSAGE_LEVEL` | *Server:* Invalid parameter value - MessageLevel must be between 0-28.<br><sub>"ReadMessages"</sub> |
| `16#8D52` | `ERR_INVALID_PARAM_EMITTERID_EQUALS_LISTENERID` | Invalid param emitterid equals listenerid. |
| `16#8D53` | `ERR_INVALID_PARAM_EMITTERID_INCOMPATIBLE_ACTION` | Invalid param emitterid incompatible action. |
| `16#8D54` | `ERR_INVALID_PARAM_TRIGGER_MODE_UNKNOWN` | Invalid param trigger mode unknown. |
| `16#8D55` | `ERR_INVALID_PARAM_BIT_INDEX_OUT_OF_RANGE` | Invalid param bit index out of range. |
| `16#8D56` | `ERR_INVALID_PARAM_LISTENERID_INCOMPATIBLE_TRIGGER` | Invalid param listenerid incompatible trigger. |
| `16#8D57` | `ERR_INVALID_PARAM_TRIGGER_PARAMETER_OUT_OF_RANGE` | Invalid param trigger parameter out of range. |
| `16#8D58` | `ERR_INVALID_PARAM_TRIGGER_START_BEHIND_END` | Invalid param trigger start behind end. |
| `16#8D59` | `ERR_INVALID_PARAM_TRIGGER_ERROR_MODE_UNKNOWN` | Invalid param trigger error mode unknown. |
| `16#8D60` | `ERR_INVALID_PARAM_REACTION_MODE_UNKNOWN` | Invalid param reaction mode unknown. |
| `16#8D61` | `ERR_INVALID_PARAM_CIRCPLANE_MISMATCH_CIRCMODE` | *Server:* Invalid parameter value - CircPlane does not match CircMode.<br><sub>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</sub> |
| `16#8D62` | `ERR_INVALID_PARAM_CIRCMODE_OUT_OF_RANGE` | *Server:* Invalid parameter value - CircMode outside of the allowed range 0..3.<br><sub>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</sub> |
| `16#8D63` | `ERR_INVALID_PARAM_TOLERANCE_ONLY_CIRCMODE_1` | *Server:* Invalid parameter value - Tolerance must only be used for CircMode 1.<br><sub>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</sub> |
| `16#8D64` | `ERR_INVALID_PARAM_ANGLE_ONLY_CIRCMODE_2` | *Server:* Invalid parameter value - Angle must only be used for CircMode 2.<br><sub>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</sub> |
| `16#8D65` | `ERR_INVALID_PARAM_PATH_CHOICE_OUT_OF_RANGE` | *Server:* Invalid parameter value - PathChoice outside of the allowed range 0..1. |
| `16#8D66` | `ERR_INVALID_PARAM_SHIFT_MODE_OUT_OF_RANGE` | *Server:* Invalid parameter value - Mode outside of the allowed range 0..4.<br><sub>"ShiftPosition"</sub> |
| `16#8D67` | `ERR_INVALID_PARAM_ROTATION_ANGLE_ONLY_MODE_3` | *Server:* Invalid parameter value - RotationAngle only allowed in mode 3.<br><sub>"ShiftPosition"</sub> |
| `16#8D68` | `ERR_INVALID_PARAM_TRANSFORMATION_PARAM_2_INVALID` | *Server:* Invalid parameter value - TransformationParameter_2 value does not match the selected mode.<br><sub>"ShiftPosition"</sub> |
| `16#8D69` | `ERR_INVALID_PARAM_TOOLNO_OUT_OF_RANGE` | *Server:* Invalid parameter value - ToolNo outside of the allowed range 0..254 or does not exist on the RC.<br><sub>"CalculateTool", "CalculateFrame"</sub> |
| `16#8D70` | `ERR_INVALID_PARAM_FRAMENO_OUT_OF_RANGE` | *Server:* Invalid parameter value - FrameNo outside of the allowed range 0..254 or does not exist on the RC.<br><sub>"CalculateCartesianPosition"</sub> |
| `16#8D71` | `ERR_INVALID_PARAM_TARGET_TOOLNO_OUT_OF_RANGE` | *Server:* Invalid parameter value - TargetToolNo outside of the allowed range 0..254 or does not exist on the RC.<br><sub>"CalculateCartesianPosition"</sub> |
| `16#8D72` | `ERR_INVALID_PARAM_TARGET_FRAMENO_OUT_OF_RANGE` | *Server:* Invalid parameter value - TargetFrameNo outside of the allowed range 0..254 or does not exist on the RC.<br><sub>"CalculateCartesianPosition"</sub> |
| `16#8D73` | `ERR_INVALID_PARAM_ERR_TOOLNO_INVALID` | *Server:* Invalid parameter value - ToolNo outside of the allowed range 0..254 or does not exist on the RC.<br><sub>"CalculateCartesianPosition"</sub> |
| `16#8D74` | `ERR_INVALID_PARAM_PARAMETER_ID_INVALID` | *Server:* Invalid parameter value - ParameterID does not exist on the RC.<br><sub>"ReadSystemVariable", "WriteSystemVariable"</sub> |
| `16#8D75` | `ERR_INVALID_PARAM_SUB_PARAMETER_ID_INVALID` | *Server:* Invalid parameter value - SubParameterID does not exist on the RC for the supplied ParameterID.<br><sub>"ReadSystemVariable", "WriteSystemVariable"</sub> |
| `16#8D76` | `ERR_INVALID_PARAM_SUB_PARAMETER_MUST_BE_ZERO` | *Server:* Invalid parameter value - SubParameterID must be 0 for a parameter without subparameters.<br><sub>"ReadSystemVariable", "WriteSystemVariable"</sub> |
| `16#8D77` | `ERR_INVALID_PARAM_SUB_PARAMETER_MUST_NOT_BE_ZERO` | *Server:* Invalid parameter value - SubParameterID must not be 0 for a parameter with subparameters.<br><sub>"ReadSystemVariable", "WriteSystemVariable"</sub> |
| `16#8D78` | `ERR_INVALID_PARAM_DATA_TYPE_OUT_OF_RANGE` | *Server:* Invalid parameter value - DataType outside of the allowed range 1..13.<br><sub>"WriteSystemVariable"</sub> |
| `16#8D79` | `ERR_INVALID_PARAM_DATA_TYPE_MISMATCH` | *Server:* Invalid parameter value - DataType does not match the data type of the parameter.<br><sub>"WriteSystemVariable"</sub> |
| `16#8D80` | `ERR_INVALID_PARAM_DATA_0_INVALID` | *Server:* Invalid parameter value - Data_0 contains invalid data for the target parameter.<br><sub>"WriteSystemVariable"</sub> |
| `16#8D81` | `ERR_INVALID_PARAM_DATA_1_INVALID` | *Server:* Invalid parameter value - Data_1 contains invalid data for the target parameter.<br><sub>"WriteSystemVariable"</sub> |
| `16#8D82` | `ERR_INVALID_PARAM_DATA_2_INVALID` | *Server:* Invalid parameter value - Data_2 contains invalid data for the target parameter.<br><sub>"WriteSystemVariable"</sub> |
| `16#8D83` | `ERR_INVALID_PARAM_DATA_3_INVALID` | *Server:* Invalid parameter value - Data_3 contains invalid data for the target parameter.<br><sub>"WriteSystemVariable"</sub> |
| `16#8D84` | `ERR_INVALID_PARAM_DATA_4_INVALID` | *Server:* Invalid parameter value - Data_4 contains invalid data for the target parameter.<br><sub>"WriteSystemVariable"</sub> |
| `16#8D85` | `ERR_INVALID_PARAM_DATA_5_INVALID` | *Server:* Invalid parameter value - Data_5 contains invalid data for the target parameter.<br><sub>"WriteSystemVariable"</sub> |
| `16#8D86` | `ERR_INVALID_PARAM_DATA_6_INVALID` | *Server:* Invalid parameter value - Data_6 contains invalid data for the target parameter.<br><sub>"WriteSystemVariable"</sub> |
| `16#8D87` | `ERR_INVALID_PARAM_DATA_7_INVALID` | *Server:* Invalid parameter value - Data_7 contains invalid data for the target parameter.<br><sub>"WriteSystemVariable"</sub> |
| `16#8D88` | `ERR_INVALID_PARAM_REFERENCE_FRAME_OUT_OF_RANGE` | *Server:* Invalid parameter value - ReferenceFrame outside of the allowed range 0..254 or does not exist on the RC.<br><sub>"CalculateFrame"</sub> |
| `16#8D89` | `ERR_INVALID_PARAM_LOAD_IX_OUT_OF_RANGE` | Invalid param load ix out of range. |
| `16#8D90` | `ERR_INVALID_PARAM_LOAD_IY_OUT_OF_RANGE` | Invalid param load iy out of range. |
| `16#8D91` | `ERR_INVALID_PARAM_LOAD_IZ_OUT_OF_RANGE` | Invalid param load iz out of range. |
| `16#8D92` | `ERR_INVALID_PARAM_LOAD_RX_OUT_OF_RANGE` | Invalid param load rx out of range. |
| `16#8D93` | `ERR_INVALID_PARAM_LOAD_RY_OUT_OF_RANGE` | Invalid param load ry out of range. |
| `16#8D94` | `ERR_INVALID_PARAM_LOAD_RZ_OUT_OF_RANGE` | Invalid param load rz out of range. |
| `16#8D95` | `ERR_INVALID_PARAM_SERVER_LOG_ID_UNKNOWN` | Invalid param server log id unknown. |
| `16#8D96` | `ERR_INVALID_PARAM_SERVER_LOG_START_LINE_UNKNOWN` | Invalid param server log start line unknown. |
| `16#8D97` | `ERR_INVALID_PARAM_SERVER_LOG_CONTEXT_FILTER_UNKNOWN` | Invalid param server log context filter unknown. |
| `16#8D98` | `ERR_INVALID_PARAM_CIRCMODE_UNKNOWN` | Invalid param circmode unknown. |

## Optional values not supported

<a id="optional"></a>

The value is valid in SRCI, but optional, and this robot does not support it. Use a value that the
robot supports – typically the default of the parameter.

| Code<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Meaning<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| `16#8E03` | `ERR_OPTIONAL_PARAM_DECELERATION_RATE_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - DecelerationRate.<br><sub>blocks with "DecelerationRate"</sub> |
| `16#8E04` | `ERR_OPTIONAL_PARAM_JERK_RATE_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - JerkRate.<br><sub>blocks with "JerkRate"</sub> |
| `16#8E05` | `ERR_OPTIONAL_PARAM_BLENDING_MODE_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - BlendingMode.<br><sub>blocks with "BlendingMode"</sub> |
| `16#8E06` | `ERR_OPTIONAL_PARAM_TIME_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - Time.<br><sub>blocks with "Time"</sub> |
| `16#8E07` | `ERR_OPTIONAL_PARAM_POSITION_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - Position.<br><sub>blocks with "Position"</sub> |
| `16#8E08` | `ERR_OPTIONAL_PARAM_ORI_MODE_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - OriMode.<br><sub>blocks with "OriMode"</sub> |
| `16#8E09` | `ERR_OPTIONAL_PARAM_CONFIG_MODE_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - ConfigMode.<br><sub>blocks with "ConfigMode"</sub> |
| `16#8E10` | `ERR_OPTIONAL_PARAM_TURN_MODE_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - TurnMode.<br><sub>blocks with "TurnMode"</sub> |
| `16#8E11` | `ERR_OPTIONAL_PARAM_TRAJECTORY_MODE_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - TrajectoryMode.<br><sub>"ReturnToPrimary"</sub> |
| `16#8E12` | `ERR_OPTIONAL_PARAM_OPERATION_MODE_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - OperationMode.<br><sub>"SetOperationMode"</sub> |
| `16#8E13` | `ERR_OPTIONAL_PARAM_INC_ROTATION_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - IncrementalRotation.<br><sub>"GroupJog"</sub> |
| `16#8E14` | `ERR_OPTIONAL_PARAM_INC_TRANSLATION_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - IncrementalTranslation.<br><sub>"GroupJog"</sub> |
| `16#8E16` | `ERR_OPTIONAL_PARAM_STEP_MODE_EXACT_STOP_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - StepMode Exact Stop.<br><sub>"EnableRobot"</sub> |
| `16#8E17` | `ERR_OPTIONAL_PARAM_STEP_MODE_BLENDING_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - StepMode Blending.<br><sub>"EnableRobot"</sub> |
| `16#8E19` | `ERR_CONFIG_MODES_MUST_BE_IDENTICAL` | Only identical config modes for shoulder, elbow and wrist are supported. |
| `16#8E20` | `ERR_OPTIONAL_PARAM_MODIFIED_CONVENTION_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - ModifiedConvention.<br><sub>"ReadDHParameter"</sub> |
| `16#8E21` | `ERR_OPTIONAL_PARAM_WAIT_AT_BLENDING_POINT_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - WaitAtBlendingPoint.<br><sub>"ExchangeConfig"</sub> |
| `16#8E22` | `ERR_OPTIONAL_PARAM_EXTERNAL_TCP_NOT_SUPPORTED` | *Server:* Optional parameter not supported - ExternalTCP.<br><sub>"CalculateTool", "CalculateFrame"</sub> |
| `16#8E23` | `ERR_OPTIONAL_PARAM_ANGLE_NOT_SUPPORTED` | *Server:* Optional parameter not supported - Angle.<br><sub>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</sub> |
| `16#8E24` | `ERR_OPTIONAL_PARAM_PATH_CHOICE_NOT_SUPPORTED` | *Server:* Optional parameter not supported - PathChoice.<br><sub>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</sub> |
| `16#8E25` | `ERR_OPTIONAL_PARAM_TOLERANCE_NOT_SUPPORTED` | *Server:* Optional parameter not supported - Tolerance.<br><sub>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</sub> |
| `16#8E26` | `ERR_OPTIONAL_PARAM_TRANSFORMATION_PARAM2_NOT_SUPPORTED` | *Server:* Optional parameter not supported - TransformationParameter_2.<br><sub>"ShiftPosition"</sub> |
| `16#8E27` | `ERR_OPTIONAL_PARAM_ROTATION_ANGLE_NOT_SUPPORTED` | *Server:* Optional parameter not supported - RotationAngle.<br><sub>"ShiftPosition"</sub> |
| `16#8E28` | `ERR_OPTIONAL_PARAM_VALUE_NOT_SUPPORTED` | *Server:* Optional parameter value not supported - Mode.<br><sub>"CalculateTool", "CalculateFrame"</sub> |
| `16#8E30` | `ERR_OPTIONAL_PARAM_RELATIVE_POS_NOT_SUPPORTED` | *Server:* Optional parameter not supported - RelativePosition.<br><sub>blocks with "RelativePosition"</sub> |
| `16#8E31` | `ERR_OPTIONAL_PARAM_MAXIMUM_DISTANCE_NOT_SUPPORTED` | Optional parameter not supported - Maximum Distance. |
| `16#8E32` | `ERR_OPTIONAL_PARAM_CIRCMODE_VALUE_NOT_SUPPORTED` | Optional parameter value not supported - CircMode. |
| `16#8E33` | `ERR_OPTIONAL_PARAM_IX_NOT_SUPPORTED` | Optional parameter not supported - IX. |
| `16#8E34` | `ERR_OPTIONAL_PARAM_IY_NOT_SUPPORTED` | Optional parameter not supported - IY. |
| `16#8E35` | `ERR_OPTIONAL_PARAM_IZ_NOT_SUPPORTED` | Optional parameter not supported - IZ. |
| `16#8E36` | `ERR_OPTIONAL_PARAM_RX_NOT_SUPPORTED` | Optional parameter not supported - RX. |
| `16#8E37` | `ERR_OPTIONAL_PARAM_RY_NOT_SUPPORTED` | Optional parameter not supported - RY. |
| `16#8E38` | `ERR_OPTIONAL_PARAM_RZ_NOT_SUPPORTED` | Optional parameter not supported - RZ. |
| `16#8E39` | `ERR_OPTIONAL_PARAM_INCREMENTAL_JOG_NOT_SUPPORTED` | Optional parameter not supported - IncrementalJog. |

## Command not possible

<a id="command"></a>

The command as a whole cannot be executed now: not implemented by the robot, a second instance not
allowed, the wrong sequence, local operation mode.

| Code<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Meaning<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| `16#8F04` | `ERR_EMITTER_ID_MUST_NOT_BE_ZERO` | *Server:* Specified Emitter ID must not be 0.<br><sub>blocks with "EmitterID"</sub> |
| `16#8F10` | `ERR_INVALID_PARAM_EXECUTION_MODE` | *Server:* Invalid parameter value - Execution mode.<br><sub>all blocks</sub> |
| `16#8F11` | `ERR_CMD_NOT_IMPLEMENTED` | *Server:* Command not implemented.<br><sub>all blocks</sub> |
| `16#8F12` | `ERR_CMD_ONLY_ONE_INSTANCE_ALLOWED` | *Server:* Only one instance of this command is allowed.<br><sub>"EnableRobot", "GroupJog", "ReturnToPrimary", "ExchangeConfig"</sub> |
| `16#8F13` | `ERR_CMD_REQUIRES_INTERRUPT_OR_IDLE_STATE` | *Server:* Command requires an active interrupt or idle state to be executed.<br><sub>"GroupJog", "ReturnToPrimary"</sub> |
| `16#8F14` | `ERR_CMD_NOT_ALLOWED_DURING_ACTIVE_INTERRUPT` | *Server:* Command cannot be executed during active interrupt.<br><sub>"ReturnToPrimary"</sub> |
| `16#8F15` | `ERR_SECONDARY_SEQUENCE_BLOCKED_BY_CMD` | *Server:* Secondary sequence is blocked by command (e.g. GroupJog, ReturnToPrimary). No other commands may be buffered in secondary sequence All commands processed in secondary sequence. |
| `16#8F16` | `ERR_SECONDARY_SEQUENCE_NOT_ACTIVE` | *Server:* The secondary sequence is not active. Commands may only be buffered in this sequence if it is active.<br><sub>blocks with "SequenceFlag"</sub> |
| `16#8F17` | `ERR_SECONDARY_SEQUENCE_NOT_EMPTY` | *Server:* Secondary sequence is not empty. The command requires the secondary sequence to be empty.<br><sub>"GroupJog", "ReturnToPrimary"</sub> |
| `16#8F18` | `ERR_TRANSACTION_NOT_POSSIBLE_IN_STATE_MACHINE` | *Server:* Transaction not possible in the state machine.<br><sub>all blocks</sub> |
| `16#8F19` | `ERR_CMD_NOT_POSSIBLE_BY_OP_MODE_LOCAL` | *Server:* Cannot execute command because current operation mode is local.<br><sub>that are not available in local modes</sub> |
| `16#8F20` | `ERR_CMD_TYPE_OUT_OF_RANGE` | *Server:* Command type out of range.<br><sub>all blocks</sub> |
| `16#8F21` | `ERR_CMD_NOT_POSSIBLE_DURING_CALL_SUB_PROGRAM` | *Server:* Execution of this CMD is not possible while CallSubprogram is in progress in the sequence.<br><sub>"SetSequence", "GroupJog"</sub> |
| `16#8F36` | `ERR_OPERATION_NOT_POSSIBLE_SEE_LOG` | *Server:* Operation not possible. See MessageLog for further information.<br><sub>all blocks</sub> |
| `16#8FFF` | `ERR_INTERNAL_ERROR_DURING_CMD` | *Server:* An RC internal error occurred during execution of this command. Check the message log for additional information.<br><sub>all blocks</sub> |

## Internal errors of the robot interpreter

<a id="internal"></a>

The robot interpreter could not decode or manage a command. These point to a problem in the
interface (telegram content, command register) rather than in your program; note the code and the
message log and contact the robot vendor if it repeats.

| Code<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Meaning<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| `16#9A01` | `ERR_INTERNAL_ERROR` | *Server:* Internal error. |
| `16#9A02` | `ERR_DESERIALIZE_ERROR` | *Server:* Internal error in deserialize. |
| `16#9A03` | `ERR_CMD_ID_OUT_OF_RANGE` | *Server:* CMD ID out of range 1.ACR_Length. |
| `16#9A04` | `ERR_FRAGMENT_LENGTH_INVALID` | *Server:* Invalid fragment length. |
| `16#9A05` | `ERR_CMD_PRIORITY_CHANGED` | *Server:* Command priority or type changed during runtime. |
| `16#9A06` | `ERR_TRIED_TO_RESET_NONEMPTY_ACR_REGISTER` | *Server:* Tried to reset a non-empty ACR entry. |
| `16#9A07` | `ERR_SEQUENCE_PAYLOAD_INVALID_LENGTH` | *Server:* Error: Invalid Sequence payload length (e.g., sequence payload length is specified 999 even if telegram length is only 100.). |
| `16#9A08` | `ERR_ACTION_BYTE_INVALID` | *Server:* Invalid ActionByte. |
| `16#9A09` | `ERR_CMD_PAYLOAD_LENGTH_INVALID` | *Server:* Invalid Command payload length. |
| `16#9A10` | `ERR_CMD_PAYLOAD_POINTER_INVALID` | *Server:* Error: Invalid Command payload pointer (e.g., Out of bounds). |
| `16#9A14` | `ERR_EXEC_MODE_CHANGE_ILLEGAL` | *Server:* Illegal Execution Mode change. |

## Warnings

<a id="warnings"></a>

The command was executed, but something needs attention.

| Code<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Meaning<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| `16#7001` | `WARN_ACYCLIC_RANGE_PLC_TO_ROB_VERY_SMALL` | *Client:* Acyclic range client to server very small. |
| `16#7002` | `WARN_ACYCLIC_RANGE_ROB_TO_PLC_VERY_SMALL` | *Client:* Acyclic range server to client very small. |
| `16#7003` | `WARN_TELEGRAM_NO_CHANGED_DURING_OPERATION` | *Client:* Telegram number was changed during operation. |
| `16#7005` | `WARN_SAVE_TOOL_FAILED` | *Client:* Save Tool locally failed. Index not available in user data. |
| `16#7006` | `WARN_SAVE_FRAME_FAILED` | *Client:* Save Frame locally failed. Index not available in user data. |
| `16#7007` | `WARN_SAVE_LOAD_FAILED` | *Client:* Save Load locally failed. Index not available in user data. |
| `16#7008` | `WARN_SAVE_WORKAREA_FAILED` | *Client:* Save WorkArea locally failed. Index not available in user data. |
| `16#7009` | `WARN_TOOL_DATA_ARRAY_NOT_START_AT_ZERO` | *Client:* Array of tool data supplied to RobotTask does not start at 0. |
| `16#7010` | `WARN_TOOL_DATA_ARRAY_TOO_SHORT` | *Client:* Array of tool data supplied to RobotTask must be longer than the number of tools on the RC. |
| `16#7011` | `WARN_TOOL_DATA_SYNC_MODE_INVALID` | *Client:* Tool data sync mode is invalid. |
| `16#7012` | `WARN_TOOL_NUMBER_SYNC_ERROR` | *Client:* Error Sync with Tool "NUMBER" (Please Enter a valid SyncMode). |
| `16#7013` | `WARN_TOOL_SYNC_BOTH_SIDES_CHANGED` | *Client:* Error Sync Data changed in both Sides with Tool "NUMBER" (Please Enter a valid SyncMode). |
| `16#7015` | `WARN_FRAME_DATA_ARRAY_NOT_START_AT_ZERO` | *Client:* Array of frame data supplied to RobotTask does not start at 0. |
| `16#7016` | `WARN_FRAME_DATA_ARRAY_TOO_SHORT` | *Client:* Array of frame data supplied to RobotTask must be longer than the number of frames on the RC. |
| `16#7017` | `WARN_FRAME_DATA_SYNC_MODE_INVALID` | *Client:* Frame data sync mode is invalid. |
| `16#7018` | `WARN_FRAME_NUMBER_SYNC_ERROR` | *Client:* Error Sync with Frame "NUMBER" (Please Enter a valid SyncMode). |
| `16#7019` | `WARN_FRAME_SYNC_BOTH_SIDES_CHANGED` | *Client:* Error Sync Data changed in both Sides with Frame "NUMBER" (Please Enter a valid SyncMode). |
| `16#7021` | `WARN_LOAD_DATA_ARRAY_NOT_START_AT_ZERO` | *Client:* Array of load data supplied to RobotTask does not start at 0. |
| `16#7022` | `WARN_LOAD_DATA_ARRAY_TOO_SHORT` | *Client:* Array of load data supplied to RobotTask must be longer than the number of tools on the RC. |
| `16#7023` | `WARN_LOAD_DATA_SYNC_MODE_INVALID` | *Client:* Load data sync mode is invalid. |
| `16#7024` | `WARN_LOAD_NUMBER_SYNC_ERROR` | *Client:* Error Sync with Load "NUMBER" (Please Enter a valid SyncMode). |
| `16#7025` | `WARN_LOAD_SYNC_BOTH_SIDES_CHANGED` | *Client:* Error Sync Data changed in both Sides with Load "NUMBER" (Please Enter a valid SyncMode). |
| `16#7027` | `WARN_WORK_AREA_ARRAY_NOT_START_AT_ZERO` | *Client:* Array of workarea data supplied to RobotTask does not start at 0. |
| `16#7028` | `WARN_WORK_AREA_ARRAY_TOO_SHORT` | *Client:* Array of workarea data supplied to RobotTask must be longer than the number of tools on the RC. |
| `16#7029` | `WARN_WORK_AREA_SYNC_MODE_INVALID` | *Client:* Workarea data sync mode is invalid. |
| `16#7030` | `WARN_WORK_AREA_NUMBER_SYNC_ERROR` | *Client:* Error Sync with WorkArea "NUMBER" (Please Enter a valid SyncMode). |
| `16#7031` | `WARN_WORK_AREA_SYNC_BOTH_SIDES_CHANGED` | *Client:* Error Sync Data changed in both Sides with WorkArea "NUMBER" (Please Enter a valid SyncMode). |
| `16#7033` | `WARN_SW_LIMITS_SYNC_MODE_INVALID` | *Client:* Software limits data sync mode is invalid. |
| `16#7034` | `WARN_SW_LIMITS_SYNC_ERROR` | *Client:* Error Sync with Software Limits (Please Enter a valid SyncMode). |
| `16#7035` | `WARN_SW_LIMITS_SYNC_BOTH_SIDES_CHANGED` | *Client:* Error Sync Data changed in both Sides with Software Limits (Please Enter a valid SyncMode). |
| `16#7037` | `WARN_DEFAULT_DYNAMICS_SYNC_MODE_INVALID` | *Client:* Default dynamics data sync mode is invalid. |
| `16#7038` | `WARN_DEFAULT_DYNAMICS_SYNC_ERROR` | *Client:* Error Sync with Default Dynamics (Please Enter a valid SyncMode). |
| `16#7039` | `WARN_DEFAULT_DYNAMICS_SYNC_BOTH_SIDES_CHANGED` | *Client:* Error Sync Data changed in both Sides with Default Dynamics (Please Enter a valid SyncMode). |
| `16#7041` | `WARN_REFERENCE_DYNAMICS_SYNC_MODE_INVALID` | *Client:* Reference dynamics data sync mode is invalid. |
| `16#7042` | `WARN_REFERENCE_DYNAMICS_SYNC_ERROR` | *Client:* Error Sync with Reference Dynamics (Please Enter a valid SyncMode). |
| `16#7043` | `WARN_REFERENCE_DYNAMICS_SYNC_BOTH_SIDES_CHANGED` | *Client:* Error Sync Data changed in both Sides with Reference Dynamics (Please Enter a valid SyncMode). |
| `16#7044` | `WARN_TOOL_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD` | *Client:* Synchronization of tool is not possible due to error in the read or write tool cmd. See dedicated message log entry for more information. |
| `16#7045` | `WARN_FRAME_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD` | *Client:* Synchronization of frame is not possible due to error in the read or write frame cmd. See dedicated message log entry for more information. |
| `16#7046` | `WARN_LOAD_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD` | *Client:* Synchronization of load is not possible due to error in the read or write load cmd. See dedicated message log entry for more information. |
| `16#7047` | `WARN_SW_LIMITS_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD` | *Client:* Synchronization of swLimits is not possible due to error in the read or write swLimits cmd. See dedicated message log entry for more information. |
| `16#7048` | `WARN_REFERENCE_DYNAMICS_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD` | *Client:* Synchronization of referenceDynamics is not possible due to error in the read or write referenceDynamics cmd. See dedicated message log entry for more information. |
| `16#7049` | `WARN_DEFAULT_DYNAMICS_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD` | *Client:* Synchronization of defaultDynamics is not possible due to error in the read or write defaultDynamics cmd. See dedicated message log entry for more information. |
| `16#7050` | `WARN_LEGACY_SRCI_ENCODING` | *Client:* Using the legacy SRCI version encoding. It will not be compatible with the newest RC interpreter versions. |
| `16#7051` | `WARN_INVALID_ROBOT_STATE_MULTIPLE_CMDS_ACTIVE` | Invalid state of the robot (more than 1 CMD active). |
| `16#7052` | `WARN_WORK_AREA_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD` | *Client:* Synchronization of workarea is not possible due to error in the read or write load cmd. See dedicated message log entry for more information. |
| `16#7301` | `WARN_HIGHPRIORITY_IGNORED_SEQ_MODE` | *Client:* HighPriority Input is ignored when a sequential ProcessingMode is selected.<br><sub>"WriteDigitalOutputs", "WriteIntegers", "WriteReals", "WriteAnalogOutputs"</sub> |
| `16#7303` | `WARN_CYCLIC_DATA_DISABLED_STILL_ACTIVE` | *Client:* Optional Cyclic data was disabled by the user but is still enabled until reinitialization of RobotTask.<br><sub>"ReadActualPositionCyclic"</sub> |
| `16#7605` | `WARN_ACR_FREE_ENTRIES_LOW` | *Client:* Number of free entries in the ACR is running out.<br><sub>all blocks</sub> |
| `16#7606` | `WARN_PARAM_CHANGE_NOT_POSSIBLE_DEACTIVATE_FIRST_CTX` | Change of parameters relevant to the execution context (e.g. ProcessingMode, SequenceFlag) is not possible. Deactivate first. |
| `16#7607` | `WARN_PARAM_CHANGE_NOT_POSSIBLE_DEACTIVATE_FIRST` | Change of parameters is not possible. Deactivate first. |
| `16#7A01` | `WARN_ACR_ALMOST_FULL` | *Server:* The ACR is almost full. Filling it completely disables the robot. Make sure to limit the number of commands in the system. |
| `16#7C03` | `WARN_FRAME_USED_IN_SEQUENCE` | *Server:* The Frame is currently used in the sequence.<br><sub>"WriteFrameData"</sub> |
| `16#7C04` | `WARN_TOOL_USED_IN_SEQUENCE` | *Server:* The Tool is currently used in the sequence.<br><sub>"WriteToolData"</sub> |
| `16#7C06` | `WARN_LOAD_USED_IN_SEQUENCE` | *Server:* The Load is currently used in the sequence.<br><sub>"WriteLoadData"</sub> |
| `16#7C08` | `WARN_HOLD_TO_RUN_REQUIRES_MOTION_IN_SEQUENCE` | HoldToRun not possible. One motion command must be in the sequence when HoldToRun is activated. |
| `16#7C12` | `WARN_TRIGGER_EVENT_WITHOUT_ASSOCIATED_ACTION` | Trigger event was emitted but no associated Action exists for specified EmitterID. |
| `16#7C13` | `WARN_TRIGGER_MODE2_NOT_SUPPORTED_FOR_ALL_MOVES` | Trigger Mode 2 (Distance in mm) is not possible for all move commands (e.g. MoveAxes). |
| `16#7C14` | `WARN_MONITORING_DOES_NOT_APPLY_TO_BUFFERED_CMDS` | *Server:* The monitoring does not apply to motion CMDs which are already buffered.<br><sub>"SetTriggerMotion"</sub> |
| `16#7C15` | `WARN_SAFE_REFERENCING_VELOCITY_REDUCED` | Motion velocity is reduced as Safe Referencing is required. |
| `16#7C16` | `WARN_SAFE_REFERENCING_ADDITIONAL_STEPS_REQUIRED` | Additional steps are required to complete the SafeReferencing. Check the MessageLog for further information. |

## Information

<a id="infos"></a>

Events reported for information, e.g. a change of the operation mode or a command that was
interrupted by the state of the robot.

| Code<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Name<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; | Meaning<br>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp; |
|---|---|---|
| `16#FF` | `INFO_RESET_WARNINGS_BY_INTERNAL_CODE` | *Server:* Internal code used to reset warnings.<br><sub>all blocks</sub> |
| `16#6001` | `INFO_LIFESIGN_TIMEOUT_TO_SMALL_AND_SET_TO_10MS` | *Client:* Lifesign smaller than lower limit. It has been increased to 10ms. |
| `16#6002` | `INFO_RECV_EXT_CART_POS_NOT_USABLE_WITH_RECV_CART_POS` | *Client:* ReceiveExtendedCartesianPosition cannot be used without ReceiveCartesianPos. RecCarPos is automatically activated. |
| `16#6003` | `INFO_RECV_EXT_JOINT_POS_NOT_USABLE_WITH_RECV_JOINT_POS` | *Client:* ReceiveExtendedJointPosition cannot be used without ReceiveJointPosition. RecJointPos is automatically activated. |
| `16#6014` | `INFO_SYNC_TOOL_DATA_DISABLED` | *Client:* Synchronization of tool data is disabled, and the data is different on the RC. Tool = "NUMBER" (Please Enter a valid SyncMode). |
| `16#6015` | `INFO_CHANGE_TOOL_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED` | *Client:* Change the Syncmode to Negative only works on Startup with PLC (TOOL). |
| `16#6020` | `INFO_SYNC_FRAME_DATA_DISABLED` | *Client:* Synchronization of frame data is disabled, and the data is different on the RC. Frame = "NUMBER" (Please Enter a valid SyncMode). |
| `16#6021` | `INFO_CHANGE_FRAME_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED` | *Client:* Change the Syncmode to Negative only works on Startup with PLC (FRAME). |
| `16#6026` | `INFO_SYNC_LOAD_DATA_DISABLED` | *Client:* Synchronization of load data is disabled, and the data is different on the RC. Load = "NUMBER" (Please Enter a valid SyncMode). |
| `16#6027` | `INFO_CHANGE_LOAD_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED` | *Client:* Change the Syncmode to Negative only works on Startup with PLC (LOAD). |
| `16#6032` | `INFO_SYNC_WORK_AREA_DISABLED` | *Client:* Synchronization of work area data is disabled, and the data is different on the RC. WorkArea = "NUMBER" (Please Enter a valid SyncMode). |
| `16#6033` | `INFO_CHANGE_WORK_AREA_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED` | *Client:* Change the Syncmode to Negative only works on Startup with PLC (WORKAREA). |
| `16#6036` | `INFO_SYNC_SWLIMIT_DISABLED` | *Client:* Synchronization of Software Limits data is disabled, and the data is different on the RC. |
| `16#6037` | `INFO_CHANGE_SWLIMITS_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED` | *Client:* Change the Syncmode to Negative only works on Startup with PLC (SW LIMITS). |
| `16#6040` | `INFO_SYNC_DEFAULT_DYNAMICS_DISABLED` | *Client:* Synchronization of default dynamics data is disabled, and the data is different on the RC. |
| `16#6041` | `INFO_CHANGE_DEFAULT_DYNAMICS_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED` | *Client:* Change the Syncmode to Negative only works on Startup with PLC (DEFAULT DYNAMICS). |
| `16#6044` | `INFO_SYNC_REFERENCE_DYNAMICS_DISABLED` | *Client:* Synchronization of reference dynamics data is disabled, and the data is different on the RC. |
| `16#6045` | `INFO_CHANGE_REFERENCE_DYNAMICS_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED` | *Client:* Change the Syncmode to Negative only works on Startup with PLC (REFERENCE DYNAMICS). |
| `16#6650` | `INFO_CONTINUOUS_UPDATE_NOT_POSSIBLE` | Continuous updating of parameters relevant to the execution context (e.g. ProcessingMode, SequenceFlag) is not possible. |
| `16#6651` | `INFO_CMD_BOUND_TO_INSTANCE_CONTINUOUS_MODE` | ommand is bound to instance on RC while executed in continuous processing mode. Reexecution is not possible before deactivating. |
| `16#6652` | `INFO_CMD_BOUND_TO_INSTANCE_TRIGGER_MODE` | Cmd bound to instance trigger mode.<br><sub>is bound to instance on RC while executed in trigger-based processing mode. Reexecution is not possible before deactivating</sub> |
| `16#6A01` | `INFO_RA_DISABLED_BY_OPMODE_CHANGE` | *Server:* RA disabled due to operation mode change. |
| `16#6A02` | `INFO_OPERATION_MODE_CHANGED` | *Server:* Operation mode changed. |
| `16#6A03` | `INFO_SERVER_STATE_RESET_BY_CLIENT_REQUEST` | *Server:* The server state has been reset on client request. Client restart may be a cause. |
| `16#6A07` | `INFO_OVERRIDE_DECREASED_TO_PREVENT_EXEEDING_MONITORING_VELOCITY` | *Server:* The actual override has been decreased to not exceed a movement's monitoring velocity. |
| `16#6A13` | `INFO_EXCESSIVE_LOGGING` | *Server:* Excessive logging may degrade system performance. |
| `16#6C01` | `INFO_COLLISION_DETECTED` | *Server:* Collision detected.<br><sub>Motion commands</sub> |
| `16#6C02` | `INFO_MOTION_ERROR` | *Server:* Error occurred during motion. Check the message buffer for more information.<br><sub>Motion commands</sub> |
| `16#6C03` | `INFO_TARGET_POS_UNREACHABLE` | *Server:* Target position not reachable.<br><sub>Motion commands</sub> |
| `16#6C04` | `INFO_SW_LIMITS_REACHED` | *Server:* Software limits reached.<br><sub>Motion commands</sub> |
| `16#6C05` | `INFO_ABORT_BY_GROUP_STOP` | *Server:* Abortion of this command was requested by a GroupStop.<br><sub>All sequence related commands</sub> |
| `16#6C06` | `INFO_ABORT_BY_MOTION_CMD` | *Server:* Abortion of this command was requested by another motion command.<br><sub>All sequence related commands</sub> |
| `16#6C07` | `INFO_READ_SW_LIMITS` | *Server:* Reading the currently used software limits. Updated software limits are active after restart.<br><sub>"ReadRobotSWLimits"</sub> |
| `16#6C08` | `INFO_FIRST_MOTION_REDUCED_VELOCITY` | *Server:* The first motion is executed with reduced velocity. |
| `16#6C09` | `INFO_NO_ACTIVE_SUBPROGRAM` | *Server:* No SubProgram was stopped because none was active.<br><sub>"StopSubprogram"</sub> |
| `16#6C11` | `INFO_JOBID_NOT_RUNNING` | *Server:* A program for the supplied JobID is not running or does not exist.<br><sub>"StopSubprogram"</sub> |
| `16#6C12` | `INFO_INSTANCEID_NOT_RUNNING` | *Server:* A program for the supplied InstanceID is not running or does not exist.<br><sub>"StopSubprogram"</sub> |
| `16#6C13` | `INFO_WAITING_AT_BLEND_ZONE` | *Server:* The robot is waiting at the blending zone.<br><sub>Motion commands</sub> |
| `16#6C14` | `INFO_JOG_INTERRUPTED_BY_GROUP_STOP` | *Server:* Jog motion was interrupted by GroupStop.<br><sub>"GroupJog"</sub> |
| `16#6C15` | `INFO_JOG_INTERRUPTED_BY_RA_STATE` | *Server:* Jog motion was interrupted by RA sequence state INTERRUPTED.<br><sub>"GroupJog"</sub> |
| `16#6C19` | `INFO_MANUAL_START_IGNORED_DURING_EMPTY_SEQ` | *Server:* Manual start is ignored when the sequence is empty.<br><sub>"EnableRobot"</sub> |
| `16#6C70` | `INFO_SERVER_LOG_OLDEST_OVERWRITTEN` | Server log oldest overwritten. |
| `16#6D51` | `INFO_PARAM_INDEX_ZERO_NOT_WRITEABLE` | *Server:* Invalid parameter value - A value was given for index 0. Index 0 is not writeable. Remove the value or change the index.<br><sub>"WriteIntegers", "WriteReals", "WriteAnalogOutputs", "ReadDigitalInputs", "ReadDigitalOutputs", "ReadIntegers", "ReadReals"</sub> |
| `16#6D52` | `INFO_PARAM_OUTPUT_BITMASK_INVALID_FOR_NON_ZERO_INDEX` | *Server:* Invalid parameter value OutputBitmask - No bitmask was given for a non zero index. Set the index to zero, or set a valid bitmask.<br><sub>"WriteDigitalOutputs"</sub> |
| `16#6D53` | `INFO_PARAM_OUTPUT_BITMASK_INVALID_FOR_ZERO_INDEX` | *Server:* Invalid parameter value OutputBitmask - A bitmask was given for a zero index. Set the bitmask to zero, or set a non zero index.<br><sub>"WriteDigitalOutputs"</sub> |
| `16#6D54` | `INFO_TRIGGER_PARAMETERS_NOT_USED` | Trigger parameters not used. |
| `16#6F01` | `INFO_CMD_INTERRUPTED_BY_RA_STATE` | *Server:* Command interrupted due to RA sequence state INTERRUPTED.<br><sub>All sequence related commands</sub> |
| `16#6F02` | `INFO_CMD_INTERRUPTED_BY_RA_NOT_ENABLED` | *Server:* Command interrupted due to RA power state NOT_ENABLED.<br><sub>All sequence related commands</sub> |
| `16#6F03` | `INFO_CMD_INTERRUPTED_BY_RA_SEQ_STATE_DURING_STEP_MODE` | *Server:* Command interrupted due to RA sequence state INTERRUPTED while single step mode is active.<br><sub>All sequence related commands</sub> |
| `16#8FFF` | `INFO_INTERNAL_ERROR_DURING_CMD` | *Server:* An RC internal error occurred during execution of this command. Check the message log for additional information. |
