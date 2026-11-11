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

<table>
<tr><th width="80">Code</th><th width="340">Meaning</th><th width="369">What to do</th></tr>
<tr><td rowspan="2"><code>1</code></td><td colspan="2"><code>ERR_INVALID_STEP</code></td></tr>
<tr><td>Invalid step.</td><td>Internal state of a block is wrong. Reset the block (Execute/Enable FALSE) and start it again; if it repeats, note the block and report it.</td></tr>
<tr><td rowspan="2"><code>2</code></td><td colspan="2"><code>ERR_INVALID_LIBRARY_PARA</code></td></tr>
<tr><td>Invalid library parameter.</td><td>A library parameter (<code>RobotLibraryParameter</code>, e.g. <code>TOOL_MAX</code>) has a value the library cannot use. Check the parameters of the library reference in the PLC project.</td></tr>
<tr><td rowspan="2"><code>3</code></td><td colspan="2"><code>ERR_INVALID_AXES_GROUP_ID</code></td></tr>
<tr><td>Invalid axes groups ID.</td><td><code>AxesGroupID</code> of the RobotTask is outside 0 … 15. Use 0 for one robot per connection.</td></tr>
<tr><td rowspan="2"><code>5</code></td><td colspan="2"><code>ERR_FUNCTION_NOT_SUPPORTED</code></td></tr>
<tr><td>Function is not supported.</td><td>The robot does not report this function in <code>RCSupportedFunctions</code>. Check the <a href="Concepts-Profiles">profile</a> of your robot and its vendor page; use another block or ask the vendor.</td></tr>
<tr><td rowspan="2"><code>6</code></td><td colspan="2"><code>ERR_TIMEOUT_CMD</code></td></tr>
<tr><td>Timeout during command execution.</td><td>The robot did not answer the command in time (5 s). Check the connection and the message log; a robot that is busy or in an error state may not take new commands.</td></tr>
<tr><td rowspan="2"><code>7</code></td><td colspan="2"><code>ERR_INVALID_PAR_CMD_SYNC_REACTION</code></td></tr>
<tr><td>Invalid command parameter SyncReaction.</td><td><code>SyncReaction</code> of the RobotTask has an undefined value. Use one of the values of <a href="Enumerations-SyncReaction">SyncReaction</a>.</td></tr>
<tr><td rowspan="2"><code>8</code></td><td colspan="2"><code>ERR_INVALID_PAR_CMD</code></td></tr>
<tr><td>Invalid command parameter - see log file for details (LogLevel Error).</td><td>A value in <code>ParCmd</code> is outside its range. <code>ErrorAddTxt</code> and the library log (level <i>Error</i>) name the parameter; the range is in the parameter table of the block.</td></tr>
<tr><td rowspan="2"><code>9</code></td><td colspan="2"><code>ERR_SYNC_STATE_PROHIBITS_COMMAND</code></td></tr>
<tr><td>Synchronisation state prohibits command execution.</td><td>The user data are not synchronized and <code>SyncReaction</code> does not allow this command now. Wait for <code>Synchronized</code>, or fix the synchronization (see <a href="Concepts-RobotTask#synchronization-of-data">RobotTask</a>).</td></tr>
<tr><td rowspan="2"><code>11</code></td><td colspan="2"><code>ERR_LOADNO_UNAVAILABLE</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - LoadNo not available on RC.<br><i>blocks with "LoadNo"</i></td><td>This <code>LoadNo</code> does not exist on the robot. Use a load that exists, or write it first with <a href="FunctionBlocks-Write-MC_WriteLoadDataFB">MC_WriteLoadDataFB</a>.</td></tr>
<tr><td rowspan="2"><code>12</code></td><td colspan="2"><code>ERR_WORKAREANO_RANGE</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - WorkAreaNo outside of the allowed range -1..254.<br><i>blocks with "WorkAreaNo"</i></td><td><code>WorkAreaNo</code> is outside -1 … 254.</td></tr>
<tr><td rowspan="2"><code>13</code></td><td colspan="2"><code>ERR_WORKAREANO_UNAVAILABLE</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - LoadNo not available on RC.<br><i>blocks with "LoadNo"</i></td><td>This work area does not exist on the robot. Write it first with <a href="FunctionBlocks-WorkAreas-MC_WriteWorkAreaFB">MC_WriteWorkAreaFB</a>.</td></tr>
<tr><td rowspan="2"><code>14</code></td><td colspan="2"><code>ERR_TRIGGERMODE_NOT_ALLOWED</code></td></tr>
<tr><td><i>Client:</i> Specified TriggerMode not allowed.<br><i>blocks with "TriggerMode"</i></td><td>The block does not accept this <code>TriggerMode</code>. See its parameter table.</td></tr>
<tr><td rowspan="2"><code>15</code></td><td colspan="2"><code>ERR_FRAMECALCULATIONMODE_INVALID</code></td></tr>
<tr><td><i>Client:</i> Specified Frame calculation mode not valid.<br><i>blocks with "FrameCalculationMode"</i></td><td>Undefined <code>FrameCalculationMode</code>. Use a value of the enumeration.</td></tr>
<tr><td rowspan="2"><code>16</code></td><td colspan="2"><code>ERR_SYNC_TOOL_COUNT_RC_HIGHER_THAN_PLC</code></td></tr>
<tr><td>RC tool count higher than PLC tool count -&gt; Synchronization not possible.</td><td>The robot has more tools than the PLC array can hold. Increase <code>TOOL_MAX</code> of the library (or the Python array) to at least the highest tool index of the robot + 1.</td></tr>
<tr><td rowspan="2"><code>17</code></td><td colspan="2"><code>ERR_SYNC_LOAD_COUNT_RC_HIGHER_THAN_PLC</code></td></tr>
<tr><td>RC load count higher than PLC load count -&gt; Synchronization not possible.</td><td>The robot has more loads than the PLC array can hold. Increase <code>LOAD_MAX</code>.</td></tr>
<tr><td rowspan="2"><code>18</code></td><td colspan="2"><code>ERR_SYNC_FRAME_COUNT_RC_HIGHER_THAN_PLC</code></td></tr>
<tr><td>RC frame count higher than PLC frame count -&gt; Synchronization not possible.</td><td>The robot has more frames than the PLC array can hold. Increase <code>FRAME_MAX</code>.</td></tr>
<tr><td rowspan="2"><code>19</code></td><td colspan="2"><code>ERR_SYNC_WORKAREA_COUNT_RC_HIGHER_THAN_PLC</code></td></tr>
<tr><td>RC workarea count higher than PLC workarea count -&gt; Synchronization not possible.</td><td>The robot has more work areas than the PLC array can hold. Increase <code>WORK_AREAS_MAX</code>.</td></tr>
<tr><td rowspan="2"><code>16#A1</code></td><td colspan="2"><code>ERR_TELEGRAM_CONTROL_MISMATCH_TELEGRAM_STATE_0xA1</code></td></tr>
<tr><td>Telegram control does not match the telegram state.</td><td>The interface lost its initialization (e.g. the robot was restarted). Reset <code>Enable</code> of the RobotTask and set it again; the message log may tell the reason.</td></tr>
<tr><td rowspan="2"><code>16#A2</code></td><td colspan="2"><code>ERR_INIT_LOST_UNKNOWN_0xA2</code></td></tr>
<tr><td>Initialization lost for unknown reason. See message log after reinitializing.</td><td>The interface lost its initialization (e.g. the robot was restarted). Reset <code>Enable</code> of the RobotTask and set it again; the message log may tell the reason.</td></tr>
<tr><td rowspan="2"><code>16#A3</code></td><td colspan="2"><code>ERR_TELEGRAM_LENGTH_MISMATCH_0xA3</code></td></tr>
<tr><td>Telegram length does not match the length provided in the communication interface.</td><td>The telegram lengths of PLC and robot differ. Use the same input and output lengths on both sides (fieldbus modules or bridge).</td></tr>
<tr><td rowspan="2"><code>16#A4</code></td><td colspan="2"><code>ERR_SRCI_MAJOR_VERSION_INCOMPATIBLE_0xA4</code></td></tr>
<tr><td>Incompatible major SRCI version.</td><td>The robot speaks another SRCI major version than the library. Update the robot interpreter or use a matching library.</td></tr>
<tr><td rowspan="2"><code>16#A5</code></td><td colspan="2"><code>ERR_LIFESIGN_TIMEOUT_0xA5</code></td></tr>
<tr><td>Lifesign timeout.</td><td>No new LifeSign in time. Check the cycle time of the PLC task and increase <code>LifeSignTimeOut</code> (some robots pause it after an error); check the fieldbus.</td></tr>
<tr><td rowspan="2"><code>16#A6</code></td><td colspan="2"><code>ERR_CYCLIC_DATA_TOO_LARGE_0xA6</code></td></tr>
<tr><td>The selected optional cyclic data does not fit in the given telegram size.</td><td>The selected optional cyclic data do not fit into the telegram. Select fewer of them or use a longer telegram.</td></tr>
<tr><td rowspan="2"><code>16#A7</code></td><td colspan="2"><code>ERR_INTERFACE_WAS_RESET_AFTER_INIT_0xA7</code></td></tr>
<tr><td>The robot interface was reset after being initialized.</td><td>The interface lost its initialization (e.g. the robot was restarted). Reset <code>Enable</code> of the RobotTask and set it again; the message log may tell the reason.</td></tr>
<tr><td rowspan="2"><code>16#A8</code></td><td colspan="2"><code>ERR_TELEGRAM_SEQ_TIMEOUT_0xA8</code></td></tr>
<tr><td>Telegram sequence timeout.</td><td>A multi-part telegram was not completed in time. Check the cycle time and the fieldbus.</td></tr>
<tr><td rowspan="2"><code>16#A9</code></td><td colspan="2"><code>ERR_TELEGRAM_NO_CHANGED_AFTER_INIT_0xA9</code></td></tr>
<tr><td>The telegram number changed after initialization.</td><td>The telegram configuration (number, two sequences) is invalid or not supported by the other side. Configure both sides the same way and reinitialize.</td></tr>
<tr><td rowspan="2"><code>16#AA</code></td><td colspan="2"><code>ERR_AXESGROUP_ID_INVALID_0xAA</code></td></tr>
<tr><td>Invalid AxesGroupID.</td><td><code>AxesGroupID</code> is not valid (0 … 15) or unknown to the robot.</td></tr>
<tr><td rowspan="2"><code>16#AB</code></td><td colspan="2"><code>ERR_TELEGRAM_NUMBER_INVALID_0xAB</code></td></tr>
<tr><td>Telegram number is invalid. E.g. TwoSequences is only activated in one direction.</td><td>The telegram configuration (number, two sequences) is invalid or not supported by the other side. Configure both sides the same way and reinitialize.</td></tr>
<tr><td rowspan="2"><code>16#AC</code></td><td colspan="2"><code>ERR_TELEGRAM_NUMBER_NOT_SUPPORTED_0xAC</code></td></tr>
<tr><td>Telegram Number is not supported.</td><td>The telegram configuration (number, two sequences) is invalid or not supported by the other side. Configure both sides the same way and reinitialize.</td></tr>
<tr><td rowspan="2"><code>16#AD</code></td><td colspan="2"><code>ERR_SERVER_CONNECTION_LOST_0xAD</code></td></tr>
<tr><td><i>Server:</i> Connection to the communication partner was lost.</td><td>The robot lost the connection to the PLC. Check the fieldbus, then reinitialize the RobotTask.</td></tr>
</table>

## Communication and initialization

<a id="communication"></a>

Problems of the cyclic telegram exchange: connection, telegram length, LifeSign, telegram sequence
and version. They are reported by the RobotTask and stop all commands. When the cause is removed,
connect again with a new rising edge of `Enable` of the RobotTask (see [RobotTask and
initialization](Concepts-RobotTask#when-the-connection-is-lost)). Codes `16#A1` … `16#AD` in the table above have the same
meaning as `16#80A1` … `16#80AD`.

<table>
<tr><th width="80">Code</th><th width="340">Meaning</th><th width="369">What to do</th></tr>
<tr><td rowspan="2"><code>16#8001</code></td><td colspan="2"><code>ERR_WRONG_TELEGRAM_STATE</code></td></tr>
<tr><td><i>Client:</i> Wrong Telegram State (Two Sequences not in both directions active).</td><td>Two sequences are not active in both directions. Configure the telegram the same way on PLC and robot.</td></tr>
<tr><td rowspan="2"><code>16#8002</code></td><td colspan="2"><code>ERR_ACYCLIC_AREA_TO_SMALL_PLC_TO_ROB</code></td></tr>
<tr><td><i>Client:</i> Acyclic area client to server too small.</td><td>The telegram is too short for the commands (PLC to robot). Use a longer telegram on both sides.</td></tr>
<tr><td rowspan="2"><code>16#8003</code></td><td colspan="2"><code>ERR_ACYCLIC_AREA_TO_SMALL_ROB_TO_PLC</code></td></tr>
<tr><td><i>Client:</i> Acyclic area server to client too small.</td><td>The telegram is too short for the responses (robot to PLC). Use a longer telegram on both sides.</td></tr>
<tr><td rowspan="2"><code>16#8004</code></td><td colspan="2"><code>ERR_LIFESIGN_TIMEOUT_0x8004</code></td></tr>
<tr><td>Lifesign timeout.</td><td>No new LifeSign in time. Check the cycle time of the PLC task and increase <code>LifeSignTimeOut</code> (some robots pause it after an error); check the fieldbus.</td></tr>
<tr><td rowspan="2"><code>16#8004</code></td><td colspan="2"><code>ERR_LIFESIGN_TIMEOUT_0x8005</code></td></tr>
<tr><td><i>Client:</i> Lifesign timeout.</td><td>No new LifeSign in time. Check the cycle time of the PLC task and increase <code>LifeSignTimeOut</code> (some robots pause it after an error); check the fieldbus.</td></tr>
<tr><td rowspan="2"><code>16#8005</code></td><td colspan="2"><code>ERR_TELEGRAM_SEQ_TIMEOUT_0x8005</code></td></tr>
<tr><td><i>Client:</i> Telegram sequence timeout.</td><td>A multi-part telegram was not completed in time. Check the cycle time and the fieldbus.</td></tr>
<tr><td rowspan="2"><code>16#8007</code></td><td colspan="2"><code>ERR_AXESGROUP_INVALID</code></td></tr>
<tr><td><i>Client:</i> Assigned AxesGroup not valid.</td><td>A second RobotTask uses the same <code>AxesGroup</code>. Use one RobotTask per axes group.</td></tr>
<tr><td rowspan="2"><code>16#8008</code></td><td colspan="2"><code>ERR_PERIPHERY_INVALID</code></td></tr>
<tr><td><i>Client:</i> Assigned periphery not valid.</td><td>A second RobotTask uses the same telegram buffers. Give each RobotTask its own buffers.</td></tr>
<tr><td rowspan="2"><code>16#8009</code></td><td colspan="2"><code>ERR_INVALID_ROBOT_STATE</code></td></tr>
<tr><td><i>Client:</i> Invalid state of the robot (more than 1 CMD active).</td><td>The robot reports more than one active command where only one is possible. Reset the robot (GroupReset) and check the message log.</td></tr>
<tr><td rowspan="2"><code>16#8013</code></td><td colspan="2"><code>ERR_TELEGRAM_NUMBER_CHANGED_AFTER_INIT</code></td></tr>
<tr><td><i>Client:</i> Telegram Number changed after initialization. Reinitialize by disabling and enabling the RobotTask.</td><td>The telegram configuration was changed while connected. Reset <code>Enable</code> of the RobotTask and set it again.</td></tr>
<tr><td rowspan="2"><code>16#80A1</code></td><td colspan="2"><code>ERR_TELEGRAM_CONTROL_MISMATCH_TELEGRAM_STATE_0x80A1</code></td></tr>
<tr><td><i>Client:</i> Telegram control does not match the telegram state.</td><td>The interface lost its initialization (e.g. the robot was restarted). Reset <code>Enable</code> of the RobotTask and set it again; the message log may tell the reason.</td></tr>
<tr><td rowspan="2"><code>16#80A2</code></td><td colspan="2"><code>ERR_INIT_LOST_UNKNOWN_0x80A2</code></td></tr>
<tr><td><i>Client:</i> Initialization lost for unknown reason. See message log after reinitializing.</td><td>The interface lost its initialization (e.g. the robot was restarted). Reset <code>Enable</code> of the RobotTask and set it again; the message log may tell the reason.</td></tr>
<tr><td rowspan="2"><code>16#80A3</code></td><td colspan="2"><code>ERR_TELEGRAM_LENGTH_MISMATCH_0x80A3</code></td></tr>
<tr><td><i>Client:</i> Telegram length does not match the length provided in the communication interface, or the communication interface is too small.</td><td>The telegram lengths of PLC and robot differ. Use the same input and output lengths on both sides (fieldbus modules or bridge).</td></tr>
<tr><td rowspan="2"><code>16#80A4</code></td><td colspan="2"><code>ERR_SRCI_MAJOR_VERSION_INCOMPATIBLE_0x80A4</code></td></tr>
<tr><td><i>Client:</i> Incompatible major SRCI version.</td><td>The robot speaks another SRCI major version than the library. Update the robot interpreter or use a matching library.</td></tr>
<tr><td rowspan="2"><code>16#80A5</code></td><td colspan="2"><code>ERR_LIFESIGN_TIMEOUT_0x80A5</code></td></tr>
<tr><td><i>Client:</i> Lifesign timeout.</td><td>No new LifeSign in time. Check the cycle time of the PLC task and increase <code>LifeSignTimeOut</code> (some robots pause it after an error); check the fieldbus.</td></tr>
<tr><td rowspan="2"><code>16#80A6</code></td><td colspan="2"><code>ERR_CYCLIC_DATA_TOO_LARGE_0x80A6</code></td></tr>
<tr><td><i>Client:</i> The selected optional cyclic data does not fit in the given telegram size.</td><td>The selected optional cyclic data do not fit into the telegram. Select fewer of them or use a longer telegram.</td></tr>
<tr><td rowspan="2"><code>16#80A7</code></td><td colspan="2"><code>ERR_INTERFACE_WAS_RESET_AFTER_INIT_0x80A7</code></td></tr>
<tr><td><i>Client:</i> The robot interface was reset after being initialized.</td><td>The interface lost its initialization (e.g. the robot was restarted). Reset <code>Enable</code> of the RobotTask and set it again; the message log may tell the reason.</td></tr>
<tr><td rowspan="2"><code>16#80A8</code></td><td colspan="2"><code>ERR_TELEGRAM_SEQ_TIMEOUT_0x80A8</code></td></tr>
<tr><td>Telegram seq timeout.</td><td>A multi-part telegram was not completed in time. Check the cycle time and the fieldbus.</td></tr>
<tr><td rowspan="2"><code>16#80A8</code></td><td colspan="2"><code>ERR_TELEGRAM_SEQ_TIMEOUT_0x80A8_0x80A8</code></td></tr>
<tr><td><i>Client:</i> Telegram sequence timeout.</td><td>A multi-part telegram was not completed in time. Check the cycle time and the fieldbus.</td></tr>
<tr><td rowspan="2"><code>16#80A9</code></td><td colspan="2"><code>ERR_TELEGRAM_NO_CHANGED_AFTER_INIT_0x80A9</code></td></tr>
<tr><td><i>Client:</i> The telegram number changed after initialization.</td><td>The telegram configuration (number, two sequences) is invalid or not supported by the other side. Configure both sides the same way and reinitialize.</td></tr>
<tr><td rowspan="2"><code>16#80AA</code></td><td colspan="2"><code>ERR_AXESGROUP_ID_INVALID_0x80AA</code></td></tr>
<tr><td><i>Client:</i> Error: Invalid AxesGroupID.</td><td><code>AxesGroupID</code> is not valid (0 … 15) or unknown to the robot.</td></tr>
<tr><td rowspan="2"><code>16#80AB</code></td><td colspan="2"><code>ERR_TELEGRAM_NUMBER_INVALID_0x80AB</code></td></tr>
<tr><td><i>Client:</i> Telegram number is invalid. E.g. TwoSequences is only activated in one direction.</td><td>The telegram configuration (number, two sequences) is invalid or not supported by the other side. Configure both sides the same way and reinitialize.</td></tr>
<tr><td rowspan="2"><code>16#80AC</code></td><td colspan="2"><code>ERR_TELEGRAM_NUMBER_NOT_SUPPORTED_0x80AC</code></td></tr>
<tr><td><i>Client:</i> Telegram Number is not supported.</td><td>The telegram configuration (number, two sequences) is invalid or not supported by the other side. Configure both sides the same way and reinitialize.</td></tr>
<tr><td rowspan="2"><code>16#8A01</code></td><td colspan="2"><code>ERR_ACR_REGISER_IS_FULL</code></td></tr>
<tr><td><i>Server:</i> The ACR is full. RA is disabled.</td><td>The command register of the robot is full and the robot was disabled. Send fewer commands at once (reset finished blocks), then GroupReset and enable.</td></tr>
<tr><td rowspan="2"><code>16#8A02</code></td><td colspan="2"><code>ERR_MANDATORY_CMD_STOPPED</code></td></tr>
<tr><td><i>Server:</i> The execution of a mandatory command has been stopped. Exchange config must run for the system to run.</td><td>A mandatory command (e.g. ExchangeConfiguration) was stopped. Restart the RobotTask.</td></tr>
<tr><td rowspan="2"><code>16#8A03</code></td><td colspan="2"><code>ERR_INCONSISTENT_DATA_RECEIVED</code></td></tr>
<tr><td><i>Server:</i> Inconsistent data received. Make sure the complete telegram data is sent to RC in one frame.</td><td>The robot received a telegram that was not consistent. Copy the whole telegram in one task cycle, consistently for the fieldbus.</td></tr>
<tr><td rowspan="2"><code>16#8AAD</code></td><td colspan="2"><code>ERR_CONNECTION_LOST</code></td></tr>
<tr><td><i>Client:</i> Connection to the communication partner was lost.</td><td>The connection to the robot is lost. Check cable, fieldbus and the robot, then reset <code>Enable</code> of the RobotTask and set it again.</td></tr>
<tr><td rowspan="2"><code>16#9001</code></td><td colspan="2"><code>ERR_FATAL_ERROR_REINIT_REQUIRED</code></td></tr>
<tr><td><i>Client:</i> Fatal Error occurred. Reinitialization of Robot_Task is required.</td><td>Fatal error of the interface. Reset <code>Enable</code> of the RobotTask and set it again.</td></tr>
</table>

## Parameter checks of the library

<a id="parameters"></a>

The library checks the parameters of a command before it sends it. The robot never sees such a
command; correct the parameter named in the message and start the block again.

<table>
<tr><th width="80">Code</th><th width="340">Meaning</th><th width="369">What to do</th></tr>
<tr><td rowspan="2"><code>16#8401</code></td><td colspan="2"><code>ERR_VELOCITY_INVALID</code></td></tr>
<tr><td><i>Client:</i> Specified Velocity not valid.<br><i>blocks with "Velocity"</i></td><td>The value is outside the range the library accepts (see the parameter table). A negative rate means "use the default".</td></tr>
<tr><td rowspan="2"><code>16#8402</code></td><td colspan="2"><code>ERR_ACCELERATION_INVALID</code></td></tr>
<tr><td><i>Client:</i> Specified Acceleration not valid.<br><i>blocks with "Acceleration"</i></td><td>The value is outside the range the library accepts (see the parameter table). A negative rate means "use the default".</td></tr>
<tr><td rowspan="2"><code>16#8403</code></td><td colspan="2"><code>ERR_DECELERATION_INVALID</code></td></tr>
<tr><td><i>Client:</i> Specified Deceleration not valid.<br><i>blocks with "Deceleration"</i></td><td>The value is outside the range the library accepts (see the parameter table). A negative rate means "use the default".</td></tr>
<tr><td rowspan="2"><code>16#8404</code></td><td colspan="2"><code>ERR_JERK_INVALID</code></td></tr>
<tr><td><i>Client:</i> Specified Jerk not valid.<br><i>blocks with "Jerk"</i></td><td>The value is outside the range the library accepts (see the parameter table). A negative rate means "use the default".</td></tr>
<tr><td rowspan="2"><code>16#8405</code></td><td colspan="2"><code>ERR_CONFIGMODE_ELBOW_INVALID</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - ConfigMode Elbow.<br><i>blocks with "ConfigMode"</i></td><td><code>ConfigMode</code> has an undefined value. Use a value of <a href="Structures-ArmConfigParameter">ArmConfigParameter</a>; <code>FREE</code> lets the robot choose.</td></tr>
<tr><td rowspan="2"><code>16#8406</code></td><td colspan="2"><code>ERR_CONFIGMODE_SHOULDER_INVALID</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - ConfigMode Shoulder.<br><i>blocks with "ConfigMode"</i></td><td><code>ConfigMode</code> has an undefined value. Use a value of <a href="Structures-ArmConfigParameter">ArmConfigParameter</a>; <code>FREE</code> lets the robot choose.</td></tr>
<tr><td rowspan="2"><code>16#8407</code></td><td colspan="2"><code>ERR_CONFIGMODE_WRIST_INVALID</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - ConfigMode Wrist.<br><i>blocks with "ConfigMode"</i></td><td><code>ConfigMode</code> has an undefined value. Use a value of <a href="Structures-ArmConfigParameter">ArmConfigParameter</a>; <code>FREE</code> lets the robot choose.</td></tr>
<tr><td rowspan="2"><code>16#8409</code></td><td colspan="2"><code>ERR_TRAJECTORYMODE_INVALID</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - TrajectoryMode.<br><i>blocks with "TrajectoryMode"</i></td><td>The value is outside the range the library accepts; see the parameter table of the block.</td></tr>
<tr><td rowspan="2"><code>16#8410</code></td><td colspan="2"><code>ERR_OVERRIDE_INVALID</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - Override.<br><i>blocks with "Override"</i></td><td>The value is outside the range the library accepts; see the parameter table of the block.</td></tr>
<tr><td rowspan="2"><code>16#8411</code></td><td colspan="2"><code>ERR_ABORTINGMODE_INVALID</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - AbortingMode. Only 0: Buffer / 1: Abort are valid.<br><i>blocks with "AbortingMode"</i></td><td>The value is outside the range the library accepts; see the parameter table of the block.</td></tr>
<tr><td rowspan="2"><code>16#8412</code></td><td colspan="2"><code>ERR_TOOLNO_RANGE</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - ToolNo outside of the allowed range -1..254.<br><i>blocks with "ToolNo"</i></td><td>The number is outside -1 … 254. Use 0 for flange / world, 1 … 254 for defined data.</td></tr>
<tr><td rowspan="2"><code>16#8413</code></td><td colspan="2"><code>ERR_TOOLNO_UNAVAILABLE</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - ToolNo not available on RC.<br><i>blocks with "ToolNo"</i></td><td>This number does not exist on the robot (and not in the PLC data). Define it first or use an existing one.</td></tr>
<tr><td rowspan="2"><code>16#8414</code></td><td colspan="2"><code>ERR_FRAMENO_RANGE</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - FrameNo outside of the allowed range -1..254.<br><i>blocks with "FrameNo"</i></td><td>The number is outside -1 … 254. Use 0 for flange / world, 1 … 254 for defined data.</td></tr>
<tr><td rowspan="2"><code>16#8415</code></td><td colspan="2"><code>ERR_FRAMENO_UNAVAILABLE</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - FrameNo not available on RC.<br><i>blocks with "FrameNo"</i></td><td>This number does not exist on the robot (and not in the PLC data). Define it first or use an existing one.</td></tr>
<tr><td rowspan="2"><code>16#8416</code></td><td colspan="2"><code>ERR_ACYCLICDATA_TOO_LARGE</code></td></tr>
<tr><td><i>Client:</i> The array specified for AcyclicData exceeds the supported maximum length of 190 bytes.<br><i>"CallSubprogram"</i></td><td>More than 190 bytes <code>AcyclicData</code> for CallSubprogram. Send less data per call.</td></tr>
<tr><td rowspan="2"><code>16#8417</code></td><td colspan="2"><code>ERR_RETURNACYCLICDATA_TRUNCATED</code></td></tr>
<tr><td><i>Client:</i> The array length specified for ReturnAcyclicData is not sufficient for the returned data. The data has been truncated.<br><i>"CallSubprogram"</i></td><td>The array for the returned data is too short; the data were cut. Use a longer <code>ReturnAcyclicData</code> array.</td></tr>
<tr><td rowspan="2"><code>16#8418</code></td><td colspan="2"><code>ERR_LOADNO_RANGE</code></td></tr>
<tr><td><i>Client:</i> Invalid parameter value - LoadNo outside of the allowed range -1..254.<br><i>all blocks</i></td><td>The number is outside -1 … 254. Use 0 for flange / world, 1 … 254 for defined data.</td></tr>
<tr><td rowspan="2"><code>16#8419</code></td><td colspan="2"><code>ERR_EXPORTMODE_NOT_EXIST</code></td></tr>
<tr><td>Invalid parameter value - the requested ExportMode does not exist.</td><td>This <code>ExportMode</code> does not exist. Use 0 (output of the block).</td></tr>
<tr><td rowspan="2"><code>16#8420</code></td><td colspan="2"><code>ERR_EXPORTNAME_NOT_EXIST</code></td></tr>
<tr><td>Invalid parameter value - the requested ExportName does not exist.</td><td>The export name is unknown on the robot.</td></tr>
<tr><td rowspan="2"><code>16#8421</code></td><td colspan="2"><code>ERR_EXPORTNAME_ALREADY_EXISTS</code></td></tr>
<tr><td>The given ExportName is already exist.</td><td>An export with this name exists already. Use another name.</td></tr>
<tr><td rowspan="2"><code>16#8422</code></td><td colspan="2"><code>ERR_DATALOG_NO_MEMORY_LEFT</code></td></tr>
<tr><td>No memory is left for data log.</td><td>The robot has no memory left for the log. Delete old logs on the robot.</td></tr>
<tr><td rowspan="2"><code>16#8425</code></td><td colspan="2"><code>ERR_DATALOG_ERROR_OCCURRED</code></td></tr>
<tr><td>An Error occurred during data loging . Message encludes Error ID.</td><td>Logging failed on the robot. The message log tells why.</td></tr>
</table>

## Processing mode, sequences and triggers

<a id="processing"></a>

The combination of `ProcessingMode`, `SequenceFlag`, `EmitterID` and `ListenerID` does not fit, or
the block was used while the interface was not ready. See [Function block
behavior](Concepts-FunctionBlockBehavior), [Sequences](Concepts-Sequences) and
[Triggers](Concepts-Triggers).

<table>
<tr><th width="80">Code</th><th width="340">Meaning</th><th width="369">What to do</th></tr>
<tr><td rowspan="2"><code>16#8601</code></td><td colspan="2"><code>ERR_INTERNAL_UNDEFINED_STEP</code></td></tr>
<tr><td>Internal System Error "Undefined Step".</td><td>Internal error of the library. Reset the block and report the case with the message log.</td></tr>
<tr><td rowspan="2"><code>16#8602</code></td><td colspan="2"><code>ERR_PROCESSINGMODE_NOT_DEFINED</code></td></tr>
<tr><td><i>Client:</i> Specified ProcessingMode not defined.<br><i>blocks with "ProcessingMode"</i></td><td><code>ProcessingMode</code> has an undefined value. Use a value of <a href="Enumerations-ProcessingMode">ProcessingMode</a>.</td></tr>
<tr><td rowspan="2"><code>16#8603</code></td><td colspan="2"><code>ERR_PROCESSINGMODE_NOT_ALLOWED</code></td></tr>
<tr><td><i>Client:</i> Specified ProcessingMode not allowed.<br><i>blocks with "ProcessingMode"</i></td><td>The block does not support this <code>ProcessingMode</code>. The parameter table of the block lists the allowed modes.</td></tr>
<tr><td rowspan="2"><code>16#8604</code></td><td colspan="2"><code>ERR_EMITTERID_NOT_ALLOWED</code></td></tr>
<tr><td><i>Client:</i> Specified Emitter ID not allowed.<br><i>blocks with "EmitterID"</i></td><td>This block cannot emit a trigger, or the <code>EmitterID</code> is outside its range. See <a href="Concepts-Triggers">Triggers</a>.</td></tr>
<tr><td rowspan="2"><code>16#8605</code></td><td colspan="2"><code>ERR_LISTENERID_NOT_ALLOWED</code></td></tr>
<tr><td><i>Client:</i> Specified Listener ID not allowed.<br><i>blocks with "ListenerID"</i></td><td><code>ListenerID</code> &gt; 0 needs a trigger based <code>ProcessingMode</code> (trigger once / multiple).</td></tr>
<tr><td rowspan="2"><code>16#8609</code></td><td colspan="2"><code>ERR_PROCSEQFLAG_CHANGED</code></td></tr>
<tr><td><i>Client:</i> ProcessingMode or SequenceFlag changed during execution.<br><i>blocks with "ProcessingMode" or "SequenceFlag"</i></td><td><code>ProcessingMode</code> or <code>SequenceFlag</code> was changed while the command runs. Change them only while the block is idle.</td></tr>
<tr><td rowspan="2"><code>16#8610</code></td><td colspan="2"><code>ERR_PRIORITY_TOO_LOW</code></td></tr>
<tr><td>Specified priority to high.</td><td>The priority of the command is out of range. Use the default.</td></tr>
<tr><td rowspan="2"><code>16#8611</code></td><td colspan="2"><code>ERR_PRIORITY_TOO_HIGH</code></td></tr>
<tr><td>Specified priority to low.</td><td>The priority of the command is out of range. Use the default.</td></tr>
<tr><td rowspan="2"><code>16#8612</code></td><td colspan="2"><code>ERR_COMMANDS_NOT_ENABLED</code></td></tr>
<tr><td><i>Client:</i> Commands are not Enabled (First Robot must be initialized).<br><i>all blocks</i></td><td>The RobotTask is not initialized (yet). Start commands only when <code>RobotTask.Initialized</code> is TRUE; if it does not become TRUE, check <code>RobotTask.Error</code>, the connection and the telegram length.</td></tr>
<tr><td rowspan="2"><code>16#8613</code></td><td colspan="2"><code>ERR_ROBOT_ERROR_NO_ID</code></td></tr>
<tr><td><i>Client:</i> Error received from robot without error ID.<br><i>all blocks</i></td><td>The robot reported an error without a code. Read the message log (<code>AxesGroup.MessageLog</code>) for the text.</td></tr>
<tr><td rowspan="2"><code>16#8614</code></td><td colspan="2"><code>ERR_AXESGROUP_CHANGED</code></td></tr>
<tr><td><i>Client:</i> AxesGroup changed during execution.<br><i>all blocks</i></td><td>The <code>AxesGroup</code> input of the block was changed while it was busy. Connect a block to one axes group only.</td></tr>
<tr><td rowspan="2"><code>16#8615</code></td><td colspan="2"><code>ERR_INTERNAL_ERROR_WITHOUT_ID</code></td></tr>
<tr><td>Internal System Error "Error without Error ID.</td><td>Internal error without code. Reset the block; report it with the message log if it repeats.</td></tr>
<tr><td rowspan="2"><code>16#8616</code></td><td colspan="2"><code>ERR_SEQFLAG_NOT_ALLOWED</code></td></tr>
<tr><td><i>Client:</i> Specified SEQ Flag not allowed.<br><i>blocks with "SequenceFlag"</i></td><td>The block does not allow this <code>SequenceFlag</code>. See its parameter table and <a href="Concepts-Sequences">Sequences</a>.</td></tr>
<tr><td rowspan="2"><code>16#8617</code></td><td colspan="2"><code>ERR_AXESGROUP_CLEARED</code></td></tr>
<tr><td><i>Client:</i> AxesGroup cleared during execution.<br><i>all blocks</i></td><td>The axes group was reset while the command was running (connection lost or RobotTask restarted). Start the command again when the RobotTask is initialized.</td></tr>
<tr><td rowspan="2"><code>16#8618</code></td><td colspan="2"><code>ERR_NO_FREE_ACR_ENTRY</code></td></tr>
<tr><td><i>Client:</i> No free ACR entry available.<br><i>all blocks</i></td><td>All entries of the command register are in use: too many commands at the same time. Wait for running commands to end, reset blocks that are done, deactivate continuous and trigger commands you no longer need, or increase the library parameter <code>ACTIVE_CMD_REGISTER_ENTRIES_MAX</code>.</td></tr>
<tr><td rowspan="2"><code>16#8625</code></td><td colspan="2"><code>ERR_SEQFLAG_INVALID_IN_PROC_MODE</code></td></tr>
<tr><td><i>Client:</i> Sequence flag must be 0 in the selected ProcessingMode.<br><i>blocks with "ProcessingMode" or "SequenceFlag"</i></td><td><code>SequenceFlag</code> does not fit the <code>ProcessingMode</code>: parallel and continuous commands need <code>NO_SEQUENCE</code>, buffered commands a sequence.</td></tr>
<tr><td rowspan="2"><code>16#8626</code></td><td colspan="2"><code>ERR_LISTENERID_MUST_BE_GREATER_THAN_ZERO</code></td></tr>
<tr><td><i>Client:</i> Specified Listener ID must be &gt; 0 for selected trigger based ProcessingMode.<br><i>blocks with "ListenerID"</i></td><td>A trigger based <code>ProcessingMode</code> needs <code>ListenerID</code> &gt; 0 (the <code>EmitterID</code> of the trigger).</td></tr>
<tr><td rowspan="2"><code>16#8627</code></td><td colspan="2"><code>ERR_EMITTERID_MUST_BE_ZERO</code></td></tr>
<tr><td><i>Client:</i> Specified Emitter ID must be 0.<br><i>blocks with "EmitterID"</i></td><td>This block cannot emit a trigger here; set <code>EmitterID</code> to 0.</td></tr>
<tr><td rowspan="2"><code>16#8635</code></td><td colspan="2"><code>ERR_LISTENERID_MUST_BE_POSITIVE</code></td></tr>
<tr><td><i>Client:</i> Specified Listener ID must be a positive value (&gt;= 0).<br><i>blocks with "ListenerID"</i></td><td><code>ListenerID</code> must not be negative.</td></tr>
</table>

## State of the robot

<a id="state"></a>

The robot controller refused the command because of its current state: drives off, an error
pending, the wrong operation mode, the robot off its path, a position it cannot reach. Bring the
robot into the required state and repeat the command.

<table>
<tr><th width="80">Code</th><th width="340">Meaning</th><th width="369">What to do</th></tr>
<tr><td rowspan="2"><code>16#8C01</code></td><td colspan="2"><code>ERROR_CONTINUE_NOT_POSSIBLE_BY_NOT_ENABLED</code></td></tr>
<tr><td><i>Server:</i> Continue not possible - robot is not enabled.<br><i>"GroupContinue"</i></td><td>Switch the drives on with <a href="FunctionBlocks-General-MC_EnableRobotFB">MC_EnableRobotFB</a> first, then continue.</td></tr>
<tr><td rowspan="2"><code>16#8C02</code></td><td colspan="2"><code>ERROR_CONTINUE_NOT_POSSIBLE_BY_NOT_IN_PRIMARY_POS</code></td></tr>
<tr><td><i>Server:</i> Continue not possible - robot is not inPrimaryPosition.<br><i>"GroupContinue"</i></td><td>The robot was moved away from its path (e.g. by jogging). Run <a href="FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB">MC_ReturnToPrimaryFB</a> first, then <a href="FunctionBlocks-BasicMove-MC_GroupContinueFB">MC_GroupContinueFB</a>.</td></tr>
<tr><td rowspan="2"><code>16#8C03</code></td><td colspan="2"><code>ERR_ROBOT_DISABLED</code></td></tr>
<tr><td><i>Server:</i> Robot disabled.<br><i>"EnableRobot"</i></td><td>The drives are off. Enable the robot with <a href="FunctionBlocks-General-MC_EnableRobotFB">MC_EnableRobotFB</a>.</td></tr>
<tr><td rowspan="2"><code>16#8C04</code></td><td colspan="2"><code>ERR_ROBOT_DISABLED_BY_ERROR</code></td></tr>
<tr><td><i>Server:</i> Robot disabled due to an error.<br><i>"EnableRobot"</i></td><td>An error is pending on the robot. Acknowledge it with <a href="FunctionBlocks-General-MC_GroupResetFB">MC_GroupResetFB</a>, then enable again.</td></tr>
<tr><td rowspan="2"><code>16#8C05</code></td><td colspan="2"><code>ERR_MANDATORY_CMDS_MISSING</code></td></tr>
<tr><td><i>Server:</i> Not all mandatory commands have been called yet.<br><i>"EnableRobot"</i></td><td>The robot expects the mandatory commands of the start-up first. Wait until the RobotTask is <code>Initialized</code>.</td></tr>
<tr><td rowspan="2"><code>16#8C06</code></td><td colspan="2"><code>ERR_RI_NOT_SYNCHRONIZED</code></td></tr>
<tr><td><i>Server:</i> RI state is NOT_SYNCHRONIZED and the respective syncReaction denies enabling in this state.<br><i>"EnableRobot"</i></td><td>The user data are not synchronized and <code>SyncReaction</code> forbids enabling. Fix the synchronization or choose another <code>SyncReaction</code>.</td></tr>
<tr><td rowspan="2"><code>16#8C07</code></td><td colspan="2"><code>ERR_LIMIT_EXCEEDED_RETURN_POS</code></td></tr>
<tr><td><i>Server:</i> Limit exceeded. Move closer to return position.<br><i>"ReturnToPrimary"</i></td><td>The robot is farther from its path than <code>DistanceLimit</code> allows. Jog it closer, or increase <code>DistanceLimit</code> with care.</td></tr>
<tr><td rowspan="2"><code>16#8C08</code></td><td colspan="2"><code>ERR_SET_OPMODE_T1EXT_REQUIRED</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Must switch to T1Ext when changing between AutoExt and T2Ext.<br><i>"SetOperationMode"</i></td><td>Between <i>Automatic External</i> and <i>T2 External</i> the robot must pass <i>T1 External</i>. Switch to T1 External first.</td></tr>
<tr><td rowspan="2"><code>16#8C09</code></td><td colspan="2"><code>ERR_WRITE_DYNAMIC_FRAME</code></td></tr>
<tr><td><i>Server:</i> Cannot write to a dynamic frame (frame used by e.g. conveyor tracking).<br><i>"WriteFrameData"</i></td><td>The frame is a dynamic frame (e.g. of conveyor tracking) and cannot be written. Use another frame number.</td></tr>
<tr><td rowspan="2"><code>16#8C10</code></td><td colspan="2"><code>ERR_CONTINUE_NOT_POSSIBLE_BY_MANUAL_MODE</code></td></tr>
<tr><td><i>Server:</i> Continue not possible in manual operation mode.<br><i>"GroupContinue"</i></td><td>This robot does not continue in a manual mode. Restart the motion, or continue in automatic mode.</td></tr>
<tr><td rowspan="2"><code>16#8C12</code></td><td colspan="2"><code>ERR_FRAME_REFERENCING_INVALID</code></td></tr>
<tr><td><i>Server:</i> It is not allowed to reference a frame which already references another frame.<br><i>"WriteFrame"</i></td><td>A frame may only reference a frame that has no reference itself. Change <code>ReferenceFrame</code>.</td></tr>
<tr><td rowspan="2"><code>16#8C13</code></td><td colspan="2"><code>ERR_FRAME_INVALID</code></td></tr>
<tr><td><i>Server:</i> The referenced Frame is invalid, dynamic (frame used by e.g. conveyor tracking) or does not exist.<br><i>"WriteFrame"</i></td><td>The referenced frame does not exist or is dynamic. Check <code>ReferenceFrame</code>.</td></tr>
<tr><td rowspan="2"><code>16#8C14</code></td><td colspan="2"><code>ERR_TOOLID_DIFFERS_TARGET</code></td></tr>
<tr><td><i>Server:</i> Currently used tool ID differs from the tool ID of the target position.<br><i>"ReturnToPrimary"</i></td><td>The robot uses another tool than at the interrupted point. Select the tool of <code>OutCmd.PrimaryPosToolNo</code> and return again.</td></tr>
<tr><td rowspan="2"><code>16#8C15</code></td><td colspan="2"><code>ERR_WRITE_FRAME_DURING_MOVE</code></td></tr>
<tr><td><i>Server:</i> Writing a Frame during an active movement is not supported by this RC.<br><i>"WriteFrame"</i></td><td>This robot cannot write a frame while it moves. Write it while the robot stands still.</td></tr>
<tr><td rowspan="2"><code>16#8C16</code></td><td colspan="2"><code>ERR_WRITE_TOOL_DURING_MOVE</code></td></tr>
<tr><td><i>Server:</i> Writing a Tool during an active movement is not supported by this RC.<br><i>"WriteToolData"</i></td><td>This robot cannot write a tool while it moves. Write it while the robot stands still.</td></tr>
<tr><td rowspan="2"><code>16#8C17</code></td><td colspan="2"><code>ERR_WRITE_LOAD_DURING_MOVE</code></td></tr>
<tr><td><i>Server:</i> Writing a Load during an active movement is not supported by this RC.<br><i>"WriteLoadData"</i></td><td>This robot cannot write a load while it moves. Write it while the robot stands still.</td></tr>
<tr><td rowspan="2"><code>16#8C20</code></td><td colspan="2"><code>ERR_MANUAL_STEP_NOT_ALLOWED</code></td></tr>
<tr><td><i>Server:</i> ManualStep is not allowed in Automatic External.<br><i>"EnableRobot"</i></td><td><code>ManualStep</code> is only for the manual modes. Do not set it in Automatic External.</td></tr>
<tr><td rowspan="2"><code>16#8C21</code></td><td colspan="2"><code>ERR_MANUAL_STEP_ONLY_IN_STEP_MODE_ALLOWED</code></td></tr>
<tr><td><i>Server:</i> ManualStep is only allowed when StepMode is active.<br><i>"EnableRobot"</i></td><td>Activate a <code>StepMode</code> before using <code>ManualStep</code>.</td></tr>
<tr><td rowspan="2"><code>16#8C22</code></td><td colspan="2"><code>ERR_TOOLDATA_DIFFERS</code></td></tr>
<tr><td><i>Server:</i> The current ToolData has changed and differs from the one when the primary position was left. Returning is not possible.<br><i>"ReturnToPrimary"</i></td><td>The tool data were changed after the robot left its path; returning could end at another place. Restore the data, or use <code>AllowDifferences</code> if you are sure.</td></tr>
<tr><td rowspan="2"><code>16#8C23</code></td><td colspan="2"><code>ERR_LOADDATA_DIFFERS</code></td></tr>
<tr><td><i>Server:</i> The current LoadData has changed and differs from the one when the primary position was left. Returning is not possible.<br><i>"ReturnToPrimary"</i></td><td>The load data were changed after the robot left its path. Restore them, or use <code>AllowDifferences</code> if you are sure.</td></tr>
<tr><td rowspan="2"><code>16#8C24</code></td><td colspan="2"><code>ERR_FRAMEDATA_DIFFERS</code></td></tr>
<tr><td><i>Server:</i> The current FrameData has changed and differs from the one when the primary position was left. Returning is not possible.<br><i>"ReturnToPrimary"</i></td><td>The frame data were changed after the robot left its path. Restore them, or use <code>AllowDifferences</code> if you are sure.</td></tr>
<tr><td rowspan="2"><code>16#8C25</code></td><td colspan="2"><code>ERR_REF_FRAMEDATA_CHANGED</code></td></tr>
<tr><td><i>Server:</i> The current reference FrameData has changed and differs from the one when the primary position was left. Returning is not possible.<br><i>"ReturnToPrimary"</i></td><td>A reference frame was changed after the robot left its path. Restore it, or use <code>AllowDifferences</code> if you are sure.</td></tr>
<tr><td rowspan="2"><code>16#8C26</code></td><td colspan="2"><code>ERR_TOOLNO_DIFFERS_TARGET</code></td></tr>
<tr><td><i>Server:</i> The ToolNo differs from the one in the return position. Returning is not possible.<br><i>"ReturnToPrimary"</i></td><td>Use the <code>ToolNo</code> of the interrupted motion (<code>OutCmd.PrimaryPosToolNo</code>).</td></tr>
<tr><td rowspan="2"><code>16#8C27</code></td><td colspan="2"><code>ERR_FRAMENO_DIFFERS_TARGET</code></td></tr>
<tr><td><i>Server:</i> The FrameNo differs from the one in the return position. Returning is not possible.<br><i>"ReturnToPrimary"</i></td><td>Use the <code>FrameNo</code> of the interrupted motion (<code>OutCmd.PrimaryPosFrameNo</code>).</td></tr>
<tr><td rowspan="2"><code>16#8C28</code></td><td colspan="2"><code>ERR_CONTINUE_WHILE_STOPPING</code></td></tr>
<tr><td><i>Server:</i> Continue is not possible while the Robot is interrupting or stopping.<br><i>"GroupContinue"</i></td><td>The robot is still stopping. Wait until it stands, then continue.</td></tr>
<tr><td rowspan="2"><code>16#8C29</code></td><td colspan="2"><code>ERR_SOFTWARE_LIMITS_FOR_NON_EXISTING_AXIS</code></td></tr>
<tr><td><i>Server:</i> Software limits could not be set because values were specified for non-existing axes.<br><i>"WriteSWLimits"</i></td><td>Limits were given for axes the robot does not have. Leave them at 0 for missing axes.</td></tr>
<tr><td rowspan="2"><code>16#8C30</code></td><td colspan="2"><code>ERR_RI_NOT_SYNCHRONIZED_CONTINUE_DENIED</code></td></tr>
<tr><td><i>Server:</i> RI state is NOT_SYNCHRONIZED and the respective syncReaction denies continue in this state.<br><i>"GroupContinue"</i></td><td>The user data are not synchronized and <code>SyncReaction</code> forbids continuing. Fix the synchronization first.</td></tr>
<tr><td rowspan="2"><code>16#8C31</code></td><td colspan="2"><code>ERR_ENABLE_SWITCH_REQUIRED</code></td></tr>
<tr><td><i>Server:</i> Enable switch must be active to enable the robot.<br><i>"EnableRobot"</i></td><td>In T1/T2 press the enabling switch of the teach pendant to switch the drives on.</td></tr>
<tr><td rowspan="2"><code>16#8C32</code></td><td colspan="2"><code>ERR_MANUAL_STEP_WHILE_DISABLED</code></td></tr>
<tr><td><i>Server:</i> Manual step sent while robot not enabled.<br><i>"EnableRobot"</i></td><td>Enable the robot before you send <code>ManualStep</code>.</td></tr>
<tr><td rowspan="2"><code>16#8C33</code></td><td colspan="2"><code>ERR_JOG_NOT_ALLOWED_DURING_MOVE</code></td></tr>
<tr><td><i>Server:</i> Jog not possible during active movement.<br><i>"GroupJog"</i></td><td>Interrupt or stop the motion first (GroupInterrupt / GroupStop), then jog.</td></tr>
<tr><td rowspan="2"><code>16#8C34</code></td><td colspan="2"><code>ERR_TARGET_POS_FOR_NON_EXISTING_AXIS</code></td></tr>
<tr><td><i>Server:</i> Target position was commanded for an external axis which does not exist.<br><i>All move commands</i></td><td>The target has a value for an axis the robot does not have. Leave unused axes at 0.</td></tr>
<tr><td rowspan="2"><code>16#8C35</code></td><td colspan="2"><code>ERR_JOG_AXIS_NOT_EXIST</code></td></tr>
<tr><td><i>Server:</i> Jog of axis is not possible. Axis does not exist.<br><i>"GroupJog"</i></td><td>This axis does not exist on the robot. Jog another axis.</td></tr>
<tr><td rowspan="2"><code>16#8C36</code></td><td colspan="2"><code>ERR_INC_JOG_ONE_AXIS_ONLY</code></td></tr>
<tr><td><i>Server:</i> Incremental jog is only possible in one axis of rotation.<br><i>"GroupJog"</i></td><td>Incremental jogging works for one direction at a time. Press one direction only.</td></tr>
<tr><td rowspan="2"><code>16#8C37</code></td><td colspan="2"><code>ERR_JOBID_NOT_EXIST</code></td></tr>
<tr><td><i>Server:</i> A program for the supplied JobID does not exist.<br><i>"CallSubprogram", "StopSubprogram"</i></td><td>No program with this <code>JobID</code> exists on the robot. Check the program number in the robot.</td></tr>
<tr><td rowspan="2"><code>16#8C38</code></td><td colspan="2"><code>ERR_ONLY_ALLOWED_IN_SEQ_BUFFER</code></td></tr>
<tr><td><i>Server:</i> A program including motion commands is only allowed to be executed in a sequence buffer.<br><i>"CallSubprogram"</i></td><td>A program that moves the robot must run in a sequence: use a buffered <code>ProcessingMode</code> with a <code>SequenceFlag</code>.</td></tr>
<tr><td rowspan="2"><code>16#8C39</code></td><td colspan="2"><code>ERR_JOB_ALREADY_RUNNING</code></td></tr>
<tr><td><i>Server:</i> A program with the same number is already running. Multiple instances are not supported.<br><i>"CallSubprogram"</i></td><td>This program is already running; the robot runs one instance only. Wait for the end or stop it.</td></tr>
<tr><td rowspan="2"><code>16#8C42</code></td><td colspan="2"><code>ERR_JOBID_CHANGE_PM3_NOT_ALLOWED</code></td></tr>
<tr><td><i>Server:</i> Changing the JobID in PM 3 during runtime of this CMD is not supported.<br><i>"CallSubprogram"</i></td><td>The <code>JobID</code> cannot be changed while the program runs continuously. Stop it first.</td></tr>
<tr><td rowspan="2"><code>16#8C43</code></td><td colspan="2"><code>ERR_CONTINUE_DURING_STOPPING</code></td></tr>
<tr><td><i>Server:</i> Continue is not possible while the robot is stopping due to GroupInterrupt, GroupStop, SetSequence, or GroupJog.<br><i>"GroupContinue"</i></td><td>The robot is still stopping (GroupInterrupt, GroupStop, SetSequence or GroupJog). Wait until it stands.</td></tr>
<tr><td rowspan="2"><code>16#8C52</code></td><td colspan="2"><code>ERR_JOG_STOPPED_BY_ENABLE_RELEASED</code></td></tr>
<tr><td><i>Server:</i> GroupJog motion was stopped due to the release of the enable switch.<br><i>"GroupJog"</i></td><td>The enabling switch was released during jogging. Press it again and jog.</td></tr>
<tr><td rowspan="2"><code>16#8C53</code></td><td colspan="2"><code>ERR_SWLIMITS_NOT_ALLOWED_ROBOT_IS_OUTSIDE</code></td></tr>
<tr><td><i>Server:</i> Setting the limits is not possible because the current robot position is currently outside of those limits.<br><i>"WriteSWLimits"</i></td><td>The robot stands outside the new limits. Move it inside first, or choose limits that contain its position.</td></tr>
<tr><td rowspan="2"><code>16#8C54</code></td><td colspan="2"><code>ERR_SWLIMITS_NOT_ALLOWED_DURING_MOVE</code></td></tr>
<tr><td><i>Server:</i> Setting the limits is not possible while a motion is active.<br><i>"WriteSWLimits"</i></td><td>Write the software limits while the robot stands still.</td></tr>
<tr><td rowspan="2"><code>16#8C55</code></td><td colspan="2"><code>ERR_POSITION_NOT_REACHABLE</code></td></tr>
<tr><td>Position not reachable.</td><td>The robot cannot reach this position (outside its workspace or limits, or no solution for the configuration). Check the target, tool, frame and <code>ConfigMode</code>.</td></tr>
<tr><td rowspan="2"><code>16#8C56</code></td><td colspan="2"><code>ERR_OPMODE_CHANGE_NOT_POSSIBLE_BY_PLC</code></td></tr>
<tr><td><i>Server:</i> Change of operation mode by the PLC not possible. The RC must be in an "External" operation mode.<br><i>"SetOperationMode"</i></td><td>The robot is in a local operation mode. Select an <i>External</i> mode at the robot first.</td></tr>
<tr><td rowspan="2"><code>16#8C57</code></td><td colspan="2"><code>ERR_AUXPOINT_IDENTICAL_WITH_OTHER_POS</code></td></tr>
<tr><td><i>Server:</i> Auxpoint must not be identical to start or end position of the motion.<br><i>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</i></td><td>The auxiliary point of the circle must differ from the start and the end point.</td></tr>
<tr><td rowspan="2"><code>16#8C58</code></td><td colspan="2"><code>ERR_AUXPOINT_INVALID</code></td></tr>
<tr><td><i>Server:</i> Auxpoint invalid.<br><i>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</i></td><td>No circle passes through these points (e.g. all on one line). Choose another auxiliary point.</td></tr>
<tr><td rowspan="2"><code>16#8C59</code></td><td colspan="2"><code>ERR_CALC_NOT_POSSIBLE_BY_POS</code></td></tr>
<tr><td><i>Server:</i> Supplied positions must not be identical or at a larger distance apart.<br><i>"CalculateTool", "CalculateFrame"</i></td><td>The taught positions are identical or too far apart. Teach them again.</td></tr>
<tr><td rowspan="2"><code>16#8C60</code></td><td colspan="2"><code>ERR_CALC_NOT_POSSIBLE_BY_PARA</code></td></tr>
<tr><td><i>Server:</i> Calculation not possible with the given parameters.<br><i>"CalculateTool", "CalculateFrame"</i></td><td>The calculation is not possible with these parameters. Check the mode and the positions.</td></tr>
<tr><td rowspan="2"><code>16#8C61</code></td><td colspan="2"><code>ERR_CALC_NOT_POSSIBLE_BY_POS_ON_LINE</code></td></tr>
<tr><td><i>Server:</i> Positions must not be on one line.<br><i>"CalculateTool", "CalculateFrame"</i></td><td>The taught positions lie on one line. Teach points that span a plane.</td></tr>
<tr><td rowspan="2"><code>16#8C62</code></td><td colspan="2"><code>ERR_INV_KINEMATIC_NO_SOLUTION</code></td></tr>
<tr><td><i>Server:</i> No solution found for the given CartesianPosition.<br><i>"CalculateInverseKinematic"</i></td><td>No joint position reaches this Cartesian position. Check position, tool and frame.</td></tr>
<tr><td rowspan="2"><code>16#8C63</code></td><td colspan="2"><code>ERR_INV_KINEMATIC_SOLUTION_OUTSIDE_SWLIMITS</code></td></tr>
<tr><td><i>Server:</i> Solution is outside of the hardware limits.<br><i>"CalculateInverseKinematic", "CalculateForwardKinematic"</i></td><td>The solution exists but is outside the limits of the joints. Choose another position or configuration.</td></tr>
<tr><td rowspan="2"><code>16#8C64</code></td><td colspan="2"><code>ERR_PARAM_WRITE_PROTECTED</code></td></tr>
<tr><td><i>Server:</i> The selected parameter is write protected and can thus not be changed.<br><i>"WriteSystemVariable"</i></td><td>This system variable is read-only.</td></tr>
<tr><td rowspan="2"><code>16#8C65</code></td><td colspan="2"><code>ERR_POS_INDEX_OUT_OF_RANGE</code></td></tr>
<tr><td><i>Server:</i> Number of received positions exceeds the maximum expected number (index out of range).<br><i>"CalculateTool", "CalculateFrame"</i></td><td>More positions than the mode needs. Send only the required positions.</td></tr>
<tr><td rowspan="2"><code>16#8C66</code></td><td colspan="2"><code>ERR_POS_INDEX_MISMATCH</code></td></tr>
<tr><td><i>Server:</i> Number of received positions does not correspond to the required number for the selected mode.<br><i>"CalculateTool", "CalculateFrame"</i></td><td>The number of positions does not fit the selected mode. See the block page.</td></tr>
<tr><td rowspan="2"><code>16#8C67</code></td><td colspan="2"><code>ERR_MAXIMUM_DISTANCE_EXCEEDED</code></td></tr>
<tr><td>The defined MaximumDistance to the given target JointPosition has been exceeded. Move closer to the target or increase the MaximumDistance.</td><td>The robot is farther from the reference position than <code>MaximumDistance</code>. Move it closer or increase the value with care.</td></tr>
<tr><td rowspan="2"><code>16#8C68</code></td><td colspan="2"><code>ERR_INVALID_SAFEREFERENCE_POSITION</code></td></tr>
<tr><td>The given JointPosition does not match the RAs safe referencing position.</td><td>The position is not a safe reference position of this robot. Read the valid ones with <a href="FunctionBlocks-Additional-MC_ReadSafeReferencePositionFB">MC_ReadSafeReferencePositionFB</a>.</td></tr>
<tr><td rowspan="2"><code>16#8C69</code></td><td colspan="2"><code>ERR_SAFETY_SENSOR_NOT_TRIGGERED</code></td></tr>
<tr><td>The safety sensor did not trigger.</td><td>The safety sensor did not respond at the reference position. Check the sensor and the position.</td></tr>
<tr><td rowspan="2"><code>16#8C70</code></td><td colspan="2"><code>ERR_RESTART_WHILE_ROBOT_MOVING</code></td></tr>
<tr><td>Restart is only possible if the robot is not moving.</td><td>Stop the robot first, then restart.</td></tr>
<tr><td rowspan="2"><code>16#8C71</code></td><td colspan="2"><code>ERR_UNSUPPORTED_COMBINED_JOG</code></td></tr>
<tr><td>Simultaneous rotational and translational jog is not supported.</td><td>Jog either linear or rotational axes, not both at once.</td></tr>
<tr><td rowspan="2"><code>16#8C72</code></td><td colspan="2"><code>ERR_GROUPRESET_PENDING_MESSAGES</code></td></tr>
<tr><td>GroupReset not possible, as not all messages were transmitted yet.</td><td>Not all messages are transferred yet. Repeat GroupReset after a moment.</td></tr>
</table>

## Invalid parameter values (robot)

<a id="invalid-values"></a>

The robot controller checked a value and found it outside its range. The ranges depend on the
robot; its documentation tells the allowed values.

<table>
<tr><th width="80">Code</th><th width="340">Meaning</th><th width="369">What to do</th></tr>
<tr><td rowspan="2"><code>16#8D01</code></td><td colspan="2"><code>ERR_INVALID_PARAM_ACCELERATION_RATE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - AccelerationRate.<br><i>blocks with "AccelerationRate"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D03</code></td><td colspan="2"><code>ERR_INVALID_PARAM_BLENDING_MODE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - BlendingMode.<br><i>blocks with "BlendingMode"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D04</code></td><td colspan="2"><code>ERR_INVALID_PARAM_BLENDING_PARA</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - BlendingParameter.<br><i>blocks with "BlendingParameter"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D05</code></td><td colspan="2"><code>ERR_INVALID_PARAM_CONFIGMODE_ELBOW</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - ConfigMode Elbow.<br><i>blocks with "ConfigMode"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D06</code></td><td colspan="2"><code>ERR_INVALID_PARAM_DECELERATION_RATE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - DecelerationRate.<br><i>blocks with "DecelerationRate"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D07</code></td><td colspan="2"><code>ERR_INVALID_PARAM_VALUE_ZERO</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - No value greater than zero.<br><i>"WriteDefaultDynamics", "WriteReferenceDynamics"</i></td><td>At least one value must be greater than 0. Pass a negative value for values you do not want to change.</td></tr>
<tr><td rowspan="2"><code>16#8D08</code></td><td colspan="2"><code>ERR_INVALID_PARAM_FRAMENO</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - FrameNo.<br><i>blocks with "FrameNo"</i></td><td>The number is out of range or does not exist on the robot. Use a defined tool / frame.</td></tr>
<tr><td rowspan="2"><code>16#8D09</code></td><td colspan="2"><code>ERR_INVALID_PARAM_INC_ROTATION</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - IncrementalRotation.<br><i>"GroupJog"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D10</code></td><td colspan="2"><code>ERR_INVALID_PARAM_INC_TRANSLATION</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - IncrementalTranslation.<br><i>"GroupJog"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D11</code></td><td colspan="2"><code>ERR_INVALID_PARAM_JERK_RATE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - JerkRate.<br><i>blocks with "JerkRate"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D12</code></td><td colspan="2"><code>ERR_INVALID_PARAM_JOG_POS_AND_JOG_NEG</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Control Positive and negative jog direction was active at the same time.<br><i>"GroupJog"</i></td><td>Positive and negative direction of one axis were set at the same time. Set only one.</td></tr>
<tr><td rowspan="2"><code>16#8D13</code></td><td colspan="2"><code>ERR_INVALID_PARAM_JOINT_POS</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - JointPosition.<br><i>blocks with "JointPosition"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D14</code></td><td colspan="2"><code>ERR_INVALID_PARAM_LIFE_SIGN_TIMEOUT</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - LifesignTimeout.<br><i>"ExchangeConfiguration"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D15</code></td><td colspan="2"><code>ERR_INVALID_PARAM_SWLIMITS</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - SoftwareLimits all values must not be zero.<br><i>"WriteRobotSWLimits"</i></td><td>All limits are 0. Give the limits you want to set.</td></tr>
<tr><td rowspan="2"><code>16#8D16</code></td><td colspan="2"><code>ERR_INVALID_PARAM_LIMITVALUES</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - LimitValues.<br><i>"WriteRobotSWLimits"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D17</code></td><td colspan="2"><code>ERR_INVALID_PARAM_LOADNO</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - LoadNo.<br><i>blocks with "LoadNo"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D18</code></td><td colspan="2"><code>ERR_INVALID_PARAM_LOG_LEVEL</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - LogLevel.<br><i>"ExchangeConfiguration"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D21</code></td><td colspan="2"><code>ERR_INVALID_PARAM_MODE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Mode.<br><i>blocks with "Mode"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D22</code></td><td colspan="2"><code>ERR_INVALID_PARAM_ORI_MODE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - OriMode.<br><i>blocks with "OriMode"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D23</code></td><td colspan="2"><code>ERR_INVALID_PARAM_OVERRIDE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Override.<br><i>blocks with "Override"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D24</code></td><td colspan="2"><code>ERR_INVALID_PARAM_POSITION</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Position.<br><i>blocks with "Position"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D25</code></td><td colspan="2"><code>ERR_INVALID_PARAM_REF_DYNAMICS_LESS_THAN_ZERO</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - ReferenceDynamics all values less than zero.<br><i>"WriteReferenceDynamics"</i></td><td>All reference dynamics are negative ("do not change"); nothing would be written. Set at least one value.</td></tr>
<tr><td rowspan="2"><code>16#8D26</code></td><td colspan="2"><code>ERR_INVALID_PARAM_ACCELERATION</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Acceleration.<br><i>blocks with "Acceleration"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D27</code></td><td colspan="2"><code>ERR_INVALID_PARAM_DECELERATION</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Deceleration.<br><i>blocks with "Deceleration"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D28</code></td><td colspan="2"><code>ERR_INVALID_PARAM_JERK</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Jerk.<br><i>blocks with "Jerk"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D29</code></td><td colspan="2"><code>ERR_INVALID_PARAM_VELOCITY</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Velocity.<br><i>blocks with "Velocity"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D30</code></td><td colspan="2"><code>ERR_INVALID_PARAM_RETURN_MODE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - ReturnMode.<br><i>"ReturnToPrimary"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D31</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TARGET_SEQUENCE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - TargetSequence.<br><i>"SetSequence"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D32</code></td><td colspan="2"><code>ERR_INVALID_PARAM_OPERATION_MODE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - OperationMode.<br><i>"SetOperationMode"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D33</code></td><td colspan="2"><code>ERR_INVALID_PARAM_SYNC_REACTION</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - SyncReaction.<br><i>"LRob_ExchangeConfiguration"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D34</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TIME</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Time.<br><i>blocks with "Time"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D35</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TOOLNO</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - ToolNo.<br><i>blocks with "ToolNo"</i></td><td>The number is out of range or does not exist on the robot. Use a defined tool / frame.</td></tr>
<tr><td rowspan="2"><code>16#8D36</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TRAJECTORY_MODE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - TrajectoryMode.<br><i>"ReturnToPrimary"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D37</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TURN_MODE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - TurnMode.<br><i>blocks with "TurnMode"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D38</code></td><td colspan="2"><code>ERR_INVALID_PARAM_VELOCITY_MODE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - VelocityRate.<br><i>blocks with "VelocityRate"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D39</code></td><td colspan="2"><code>ERR_INVALID_PARAM_WAIT_FOR_NR_OF_CMD</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - WaitForNrOfCmd.<br><i>"LRob_ExchangeConfiguration"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D40</code></td><td colspan="2"><code>ERR_INVALID_PARAM_CONFIG_MODE_SHOULDER</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - ConfigMode Shoulder.<br><i>blocks with "ConfigMode"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D41</code></td><td colspan="2"><code>ERR_INVALID_PARAM_CONFIG_MODE_WRIST</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - ConfigMode Wrist.<br><i>blocks with "ConfigMode"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D42</code></td><td colspan="2"><code>ERR_INVALID_PARAM_STEP_MODE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - StepMode.<br><i>blocks with "StepMode"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D43</code></td><td colspan="2"><code>ERR_STEP_MODE_NOT_VALID</code></td></tr>
<tr><td><i>Server:</i> The supplied StopMode is not valid. Use 0, 1, or 2.<br><i>"StopSubprogram"</i></td><td><code>StopMode</code> must be 0, 1 or 2.</td></tr>
<tr><td rowspan="2"><code>16#8D44</code></td><td colspan="2"><code>ERR_STOP_MODE_2_TARGETID_NEG1</code></td></tr>
<tr><td><i>Server:</i> When StopMode 2: (Stop all subprograms) is selected, the TargetID must be -1.<br><i>"StopSubprogram"</i></td><td>With <code>StopMode</code> 2 (stop all) set <code>TargetID</code> to -1.</td></tr>
<tr><td rowspan="2"><code>16#8D45</code></td><td colspan="2"><code>ERR_STOP_MODE_0_TARGETID_NOT_NEG1</code></td></tr>
<tr><td><i>Server:</i> When StopMode 0: (Stop via JobID) is selected, the TargetID must NOT be -1.<br><i>"StopSubprogram"</i></td><td>With <code>StopMode</code> 0 (by JobID) give the JobID in <code>TargetID</code>.</td></tr>
<tr><td rowspan="2"><code>16#8D46</code></td><td colspan="2"><code>ERR_STOP_MODE_1_TARGETID_NOT_NEG1</code></td></tr>
<tr><td><i>Server:</i> When StopMode 1: (Stop via InstanceID) is selected, the TargetID must NOT be -1.<br><i>"StopSubprogram"</i></td><td>With <code>StopMode</code> 1 (by InstanceID) give the InstanceID in <code>TargetID</code>.</td></tr>
<tr><td rowspan="2"><code>16#8D47</code></td><td colspan="2"><code>ERR_INVALID_PARAM_INDEX_OUT_OF_RANGE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Index out of range.<br><i>all blocks</i></td><td>An index is outside the range of the robot. See the robot documentation for the available numbers.</td></tr>
<tr><td rowspan="2"><code>16#8D48</code></td><td colspan="2"><code>ERR_INVALID_PARAM_SAME_INDEX_MULTIPLE_TIMES</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Same index was used multiple times.<br><i>"WriteDigitalOutputs", "WriteIntegers", "WriteReals", "WriteAnalogOutputs", "ReadDigitalInputs", "ReadDigitalOutputs", "ReadIntegers", "ReadReals"</i></td><td>The same index appears twice in one command. Use each index once.</td></tr>
<tr><td rowspan="2"><code>16#8D49</code></td><td colspan="2"><code>ERR_INVALID_PARAM_MASS_EXCEEDS_PAYLOAD</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Specified mass greater than the maximum RA payload.<br><i>"WriteLoad"</i></td><td>The mass is above the payload of the robot. Check the load data.</td></tr>
<tr><td rowspan="2"><code>16#8D50</code></td><td colspan="2"><code>ERR_INVALID_PARAM_AT_LEAST_ONE_INDEX_REQUIRED</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - At least one index must not be 0 and result in a read/write operation.<br><i>"WriteDigitalOutputs", "WriteIntegers", "WriteReals", "WriteAnalogOutputs", "ReadDigitalInputs", "ReadDigitalOutputs", "ReadIntegers", "ReadReals"</i></td><td>All indexes are 0, so nothing is read or written. Set at least one index.</td></tr>
<tr><td rowspan="2"><code>16#8D51</code></td><td colspan="2"><code>ERR_INVALID_PARAM_MESSAGE_LEVEL</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - MessageLevel must be between 0-28.<br><i>"ReadMessages"</i></td><td>The robot does not accept this value. Check the range in the parameter table of the block and the limits of your robot (vendor page); leave optional values at their default.</td></tr>
<tr><td rowspan="2"><code>16#8D52</code></td><td colspan="2"><code>ERR_INVALID_PARAM_EMITTERID_EQUALS_LISTENERID</code></td></tr>
<tr><td>Invalid param emitterid equals listenerid.</td><td>A command must not listen to its own trigger. Use different IDs.</td></tr>
<tr><td rowspan="2"><code>16#8D53</code></td><td colspan="2"><code>ERR_INVALID_PARAM_EMITTERID_INCOMPATIBLE_ACTION</code></td></tr>
<tr><td>Invalid param emitterid incompatible action.</td><td>The trigger cannot start this kind of action. See <a href="Concepts-Triggers">Triggers</a>.</td></tr>
<tr><td rowspan="2"><code>16#8D54</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TRIGGER_MODE_UNKNOWN</code></td></tr>
<tr><td>Invalid param trigger mode unknown.</td><td>Undefined trigger mode. Use a value of the enumeration.</td></tr>
<tr><td rowspan="2"><code>16#8D55</code></td><td colspan="2"><code>ERR_INVALID_PARAM_BIT_INDEX_OUT_OF_RANGE</code></td></tr>
<tr><td>Invalid param bit index out of range.</td><td>The bit index is outside the range of the robot.</td></tr>
<tr><td rowspan="2"><code>16#8D56</code></td><td colspan="2"><code>ERR_INVALID_PARAM_LISTENERID_INCOMPATIBLE_TRIGGER</code></td></tr>
<tr><td>Invalid param listenerid incompatible trigger.</td><td>This command cannot be started by that trigger.</td></tr>
<tr><td rowspan="2"><code>16#8D57</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TRIGGER_PARAMETER_OUT_OF_RANGE</code></td></tr>
<tr><td>Invalid param trigger parameter out of range.</td><td>A trigger parameter (distance, time, value) is out of range.</td></tr>
<tr><td rowspan="2"><code>16#8D58</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TRIGGER_START_BEHIND_END</code></td></tr>
<tr><td>Invalid param trigger start behind end.</td><td>The start of the trigger window lies behind its end. Swap or correct the values.</td></tr>
<tr><td rowspan="2"><code>16#8D59</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TRIGGER_ERROR_MODE_UNKNOWN</code></td></tr>
<tr><td>Invalid param trigger error mode unknown.</td><td>Undefined error mode of the trigger. Use a value of the enumeration.</td></tr>
<tr><td rowspan="2"><code>16#8D60</code></td><td colspan="2"><code>ERR_INVALID_PARAM_REACTION_MODE_UNKNOWN</code></td></tr>
<tr><td>Invalid param reaction mode unknown.</td><td>Undefined reaction mode. Use a value of the enumeration.</td></tr>
<tr><td rowspan="2"><code>16#8D61</code></td><td colspan="2"><code>ERR_INVALID_PARAM_CIRCPLANE_MISMATCH_CIRCMODE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - CircPlane does not match CircMode.<br><i>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</i></td><td>The circle parameters do not fit together: <code>CircPlane</code>, <code>Tolerance</code> and <code>Angle</code> belong to certain <code>CircMode</code>s only. See <a href="Concepts-MotionParameters">Motion parameters</a> and the block page.</td></tr>
<tr><td rowspan="2"><code>16#8D62</code></td><td colspan="2"><code>ERR_INVALID_PARAM_CIRCMODE_OUT_OF_RANGE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - CircMode outside of the allowed range 0..3.<br><i>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</i></td><td>The circle parameters do not fit together: <code>CircPlane</code>, <code>Tolerance</code> and <code>Angle</code> belong to certain <code>CircMode</code>s only. See <a href="Concepts-MotionParameters">Motion parameters</a> and the block page.</td></tr>
<tr><td rowspan="2"><code>16#8D63</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TOLERANCE_ONLY_CIRCMODE_1</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Tolerance must only be used for CircMode 1.<br><i>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</i></td><td>The circle parameters do not fit together: <code>CircPlane</code>, <code>Tolerance</code> and <code>Angle</code> belong to certain <code>CircMode</code>s only. See <a href="Concepts-MotionParameters">Motion parameters</a> and the block page.</td></tr>
<tr><td rowspan="2"><code>16#8D64</code></td><td colspan="2"><code>ERR_INVALID_PARAM_ANGLE_ONLY_CIRCMODE_2</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Angle must only be used for CircMode 2.<br><i>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</i></td><td>The circle parameters do not fit together: <code>CircPlane</code>, <code>Tolerance</code> and <code>Angle</code> belong to certain <code>CircMode</code>s only. See <a href="Concepts-MotionParameters">Motion parameters</a> and the block page.</td></tr>
<tr><td rowspan="2"><code>16#8D65</code></td><td colspan="2"><code>ERR_INVALID_PARAM_PATH_CHOICE_OUT_OF_RANGE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - PathChoice outside of the allowed range 0..1.</td><td>The circle parameters do not fit together: <code>CircPlane</code>, <code>Tolerance</code> and <code>Angle</code> belong to certain <code>CircMode</code>s only. See <a href="Concepts-MotionParameters">Motion parameters</a> and the block page.</td></tr>
<tr><td rowspan="2"><code>16#8D66</code></td><td colspan="2"><code>ERR_INVALID_PARAM_SHIFT_MODE_OUT_OF_RANGE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Mode outside of the allowed range 0..4.<br><i>"ShiftPosition"</i></td><td>The parameters of ShiftPosition do not fit the selected mode. See the block page.</td></tr>
<tr><td rowspan="2"><code>16#8D67</code></td><td colspan="2"><code>ERR_INVALID_PARAM_ROTATION_ANGLE_ONLY_MODE_3</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - RotationAngle only allowed in mode 3.<br><i>"ShiftPosition"</i></td><td>The parameters of ShiftPosition do not fit the selected mode. See the block page.</td></tr>
<tr><td rowspan="2"><code>16#8D68</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TRANSFORMATION_PARAM_2_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - TransformationParameter_2 value does not match the selected mode.<br><i>"ShiftPosition"</i></td><td>The parameters of ShiftPosition do not fit the selected mode. See the block page.</td></tr>
<tr><td rowspan="2"><code>16#8D69</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TOOLNO_OUT_OF_RANGE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - ToolNo outside of the allowed range 0..254 or does not exist on the RC.<br><i>"CalculateTool", "CalculateFrame"</i></td><td>The number is out of range or does not exist on the robot. Use a defined tool / frame.</td></tr>
<tr><td rowspan="2"><code>16#8D70</code></td><td colspan="2"><code>ERR_INVALID_PARAM_FRAMENO_OUT_OF_RANGE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - FrameNo outside of the allowed range 0..254 or does not exist on the RC.<br><i>"CalculateCartesianPosition"</i></td><td>The number is out of range or does not exist on the robot. Use a defined tool / frame.</td></tr>
<tr><td rowspan="2"><code>16#8D71</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TARGET_TOOLNO_OUT_OF_RANGE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - TargetToolNo outside of the allowed range 0..254 or does not exist on the RC.<br><i>"CalculateCartesianPosition"</i></td><td>The number is out of range or does not exist on the robot. Use a defined tool / frame.</td></tr>
<tr><td rowspan="2"><code>16#8D72</code></td><td colspan="2"><code>ERR_INVALID_PARAM_TARGET_FRAMENO_OUT_OF_RANGE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - TargetFrameNo outside of the allowed range 0..254 or does not exist on the RC.<br><i>"CalculateCartesianPosition"</i></td><td>The number is out of range or does not exist on the robot. Use a defined tool / frame.</td></tr>
<tr><td rowspan="2"><code>16#8D73</code></td><td colspan="2"><code>ERR_INVALID_PARAM_ERR_TOOLNO_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - ToolNo outside of the allowed range 0..254 or does not exist on the RC.<br><i>"CalculateCartesianPosition"</i></td><td>The number is out of range or does not exist on the robot. Use a defined tool / frame.</td></tr>
<tr><td rowspan="2"><code>16#8D74</code></td><td colspan="2"><code>ERR_INVALID_PARAM_PARAMETER_ID_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - ParameterID does not exist on the RC.<br><i>"ReadSystemVariable", "WriteSystemVariable"</i></td><td>The system variable or its sub-parameter does not exist on the robot, or does not take a sub-parameter. See the robot documentation.</td></tr>
<tr><td rowspan="2"><code>16#8D75</code></td><td colspan="2"><code>ERR_INVALID_PARAM_SUB_PARAMETER_ID_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - SubParameterID does not exist on the RC for the supplied ParameterID.<br><i>"ReadSystemVariable", "WriteSystemVariable"</i></td><td>The system variable or its sub-parameter does not exist on the robot, or does not take a sub-parameter. See the robot documentation.</td></tr>
<tr><td rowspan="2"><code>16#8D76</code></td><td colspan="2"><code>ERR_INVALID_PARAM_SUB_PARAMETER_MUST_BE_ZERO</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - SubParameterID must be 0 for a parameter without subparameters.<br><i>"ReadSystemVariable", "WriteSystemVariable"</i></td><td>The system variable or its sub-parameter does not exist on the robot, or does not take a sub-parameter. See the robot documentation.</td></tr>
<tr><td rowspan="2"><code>16#8D77</code></td><td colspan="2"><code>ERR_INVALID_PARAM_SUB_PARAMETER_MUST_NOT_BE_ZERO</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - SubParameterID must not be 0 for a parameter with subparameters.<br><i>"ReadSystemVariable", "WriteSystemVariable"</i></td><td>The system variable or its sub-parameter does not exist on the robot, or does not take a sub-parameter. See the robot documentation.</td></tr>
<tr><td rowspan="2"><code>16#8D78</code></td><td colspan="2"><code>ERR_INVALID_PARAM_DATA_TYPE_OUT_OF_RANGE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - DataType outside of the allowed range 1..13.<br><i>"WriteSystemVariable"</i></td><td>The data type does not fit the system variable. Use the data type of the variable.</td></tr>
<tr><td rowspan="2"><code>16#8D79</code></td><td colspan="2"><code>ERR_INVALID_PARAM_DATA_TYPE_MISMATCH</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - DataType does not match the data type of the parameter.<br><i>"WriteSystemVariable"</i></td><td>The data type does not fit the system variable. Use the data type of the variable.</td></tr>
<tr><td rowspan="2"><code>16#8D80</code></td><td colspan="2"><code>ERR_INVALID_PARAM_DATA_0_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Data_0 contains invalid data for the target parameter.<br><i>"WriteSystemVariable"</i></td><td>The data value does not fit the system variable. Check data type and range of the variable in the robot documentation.</td></tr>
<tr><td rowspan="2"><code>16#8D81</code></td><td colspan="2"><code>ERR_INVALID_PARAM_DATA_1_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Data_1 contains invalid data for the target parameter.<br><i>"WriteSystemVariable"</i></td><td>The data value does not fit the system variable. Check data type and range of the variable in the robot documentation.</td></tr>
<tr><td rowspan="2"><code>16#8D82</code></td><td colspan="2"><code>ERR_INVALID_PARAM_DATA_2_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Data_2 contains invalid data for the target parameter.<br><i>"WriteSystemVariable"</i></td><td>The data value does not fit the system variable. Check data type and range of the variable in the robot documentation.</td></tr>
<tr><td rowspan="2"><code>16#8D83</code></td><td colspan="2"><code>ERR_INVALID_PARAM_DATA_3_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Data_3 contains invalid data for the target parameter.<br><i>"WriteSystemVariable"</i></td><td>The data value does not fit the system variable. Check data type and range of the variable in the robot documentation.</td></tr>
<tr><td rowspan="2"><code>16#8D84</code></td><td colspan="2"><code>ERR_INVALID_PARAM_DATA_4_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Data_4 contains invalid data for the target parameter.<br><i>"WriteSystemVariable"</i></td><td>The data value does not fit the system variable. Check data type and range of the variable in the robot documentation.</td></tr>
<tr><td rowspan="2"><code>16#8D85</code></td><td colspan="2"><code>ERR_INVALID_PARAM_DATA_5_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Data_5 contains invalid data for the target parameter.<br><i>"WriteSystemVariable"</i></td><td>The data value does not fit the system variable. Check data type and range of the variable in the robot documentation.</td></tr>
<tr><td rowspan="2"><code>16#8D86</code></td><td colspan="2"><code>ERR_INVALID_PARAM_DATA_6_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Data_6 contains invalid data for the target parameter.<br><i>"WriteSystemVariable"</i></td><td>The data value does not fit the system variable. Check data type and range of the variable in the robot documentation.</td></tr>
<tr><td rowspan="2"><code>16#8D87</code></td><td colspan="2"><code>ERR_INVALID_PARAM_DATA_7_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Data_7 contains invalid data for the target parameter.<br><i>"WriteSystemVariable"</i></td><td>The data value does not fit the system variable. Check data type and range of the variable in the robot documentation.</td></tr>
<tr><td rowspan="2"><code>16#8D88</code></td><td colspan="2"><code>ERR_INVALID_PARAM_REFERENCE_FRAME_OUT_OF_RANGE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - ReferenceFrame outside of the allowed range 0..254 or does not exist on the RC.<br><i>"CalculateFrame"</i></td><td>The number is out of range or does not exist on the robot. Use a defined tool / frame.</td></tr>
<tr><td rowspan="2"><code>16#8D89</code></td><td colspan="2"><code>ERR_INVALID_PARAM_LOAD_IX_OUT_OF_RANGE</code></td></tr>
<tr><td>Invalid param load ix out of range.</td><td>A value of the load (inertia or center of mass) is outside the range of the robot. Check the load data.</td></tr>
<tr><td rowspan="2"><code>16#8D90</code></td><td colspan="2"><code>ERR_INVALID_PARAM_LOAD_IY_OUT_OF_RANGE</code></td></tr>
<tr><td>Invalid param load iy out of range.</td><td>A value of the load (inertia or center of mass) is outside the range of the robot. Check the load data.</td></tr>
<tr><td rowspan="2"><code>16#8D91</code></td><td colspan="2"><code>ERR_INVALID_PARAM_LOAD_IZ_OUT_OF_RANGE</code></td></tr>
<tr><td>Invalid param load iz out of range.</td><td>A value of the load (inertia or center of mass) is outside the range of the robot. Check the load data.</td></tr>
<tr><td rowspan="2"><code>16#8D92</code></td><td colspan="2"><code>ERR_INVALID_PARAM_LOAD_RX_OUT_OF_RANGE</code></td></tr>
<tr><td>Invalid param load rx out of range.</td><td>A value of the load (inertia or center of mass) is outside the range of the robot. Check the load data.</td></tr>
<tr><td rowspan="2"><code>16#8D93</code></td><td colspan="2"><code>ERR_INVALID_PARAM_LOAD_RY_OUT_OF_RANGE</code></td></tr>
<tr><td>Invalid param load ry out of range.</td><td>A value of the load (inertia or center of mass) is outside the range of the robot. Check the load data.</td></tr>
<tr><td rowspan="2"><code>16#8D94</code></td><td colspan="2"><code>ERR_INVALID_PARAM_LOAD_RZ_OUT_OF_RANGE</code></td></tr>
<tr><td>Invalid param load rz out of range.</td><td>A value of the load (inertia or center of mass) is outside the range of the robot. Check the load data.</td></tr>
<tr><td rowspan="2"><code>16#8D95</code></td><td colspan="2"><code>ERR_INVALID_PARAM_SERVER_LOG_ID_UNKNOWN</code></td></tr>
<tr><td>Invalid param server log id unknown.</td><td>No server log with this ID. Use -1 for the latest or the ID from CreateServerLog.</td></tr>
<tr><td rowspan="2"><code>16#8D96</code></td><td colspan="2"><code>ERR_INVALID_PARAM_SERVER_LOG_START_LINE_UNKNOWN</code></td></tr>
<tr><td>Invalid param server log start line unknown.</td><td><code>StartLine</code> is behind the end of the log.</td></tr>
<tr><td rowspan="2"><code>16#8D97</code></td><td colspan="2"><code>ERR_INVALID_PARAM_SERVER_LOG_CONTEXT_FILTER_UNKNOWN</code></td></tr>
<tr><td>Invalid param server log context filter unknown.</td><td>A context in <code>ContextFilter</code> is unknown to the robot.</td></tr>
<tr><td rowspan="2"><code>16#8D98</code></td><td colspan="2"><code>ERR_INVALID_PARAM_CIRCMODE_UNKNOWN</code></td></tr>
<tr><td>Invalid param circmode unknown.</td><td>Undefined <code>CircMode</code>. Use a value of <a href="Enumerations-CircMode">CircMode</a>.</td></tr>
</table>

## Optional values not supported

<a id="optional"></a>

The value is valid in SRCI, but optional, and this robot does not support it. Use a value that the
robot supports – typically the default of the parameter.

<table>
<tr><th width="80">Code</th><th width="340">Meaning</th><th width="369">What to do</th></tr>
<tr><td rowspan="2"><code>16#8E03</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_DECELERATION_RATE_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - DecelerationRate.<br><i>blocks with "DecelerationRate"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E04</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_JERK_RATE_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - JerkRate.<br><i>blocks with "JerkRate"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E05</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_BLENDING_MODE_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - BlendingMode.<br><i>blocks with "BlendingMode"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E06</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_TIME_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - Time.<br><i>blocks with "Time"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E07</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_POSITION_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - Position.<br><i>blocks with "Position"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E08</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_ORI_MODE_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - OriMode.<br><i>blocks with "OriMode"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E09</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_CONFIG_MODE_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - ConfigMode.<br><i>blocks with "ConfigMode"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E10</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_TURN_MODE_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - TurnMode.<br><i>blocks with "TurnMode"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E11</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_TRAJECTORY_MODE_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - TrajectoryMode.<br><i>"ReturnToPrimary"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E12</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_OPERATION_MODE_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - OperationMode.<br><i>"SetOperationMode"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E13</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_INC_ROTATION_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - IncrementalRotation.<br><i>"GroupJog"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E14</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_INC_TRANSLATION_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - IncrementalTranslation.<br><i>"GroupJog"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E16</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_STEP_MODE_EXACT_STOP_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - StepMode Exact Stop.<br><i>"EnableRobot"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E17</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_STEP_MODE_BLENDING_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - StepMode Blending.<br><i>"EnableRobot"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E19</code></td><td colspan="2"><code>ERR_CONFIG_MODES_MUST_BE_IDENTICAL</code></td></tr>
<tr><td>Only identical config modes for shoulder, elbow and wrist are supported.</td><td>This robot needs the same <code>ConfigMode</code> for shoulder, elbow and wrist.</td></tr>
<tr><td rowspan="2"><code>16#8E20</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_MODIFIED_CONVENTION_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - ModifiedConvention.<br><i>"ReadDHParameter"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E21</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_WAIT_AT_BLENDING_POINT_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - WaitAtBlendingPoint.<br><i>"ExchangeConfig"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E22</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_EXTERNAL_TCP_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter not supported - ExternalTCP.<br><i>"CalculateTool", "CalculateFrame"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E23</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_ANGLE_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter not supported - Angle.<br><i>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E24</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_PATH_CHOICE_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter not supported - PathChoice.<br><i>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E25</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_TOLERANCE_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter not supported - Tolerance.<br><i>"MoveCircularAbsolute", "MoveCircularRelative", "MoveCircularCam"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E26</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_TRANSFORMATION_PARAM2_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter not supported - TransformationParameter_2.<br><i>"ShiftPosition"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E27</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_ROTATION_ANGLE_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter not supported - RotationAngle.<br><i>"ShiftPosition"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E28</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_VALUE_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter value not supported - Mode.<br><i>"CalculateTool", "CalculateFrame"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E30</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_RELATIVE_POS_NOT_SUPPORTED</code></td></tr>
<tr><td><i>Server:</i> Optional parameter not supported - RelativePosition.<br><i>blocks with "RelativePosition"</i></td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E31</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_MAXIMUM_DISTANCE_NOT_SUPPORTED</code></td></tr>
<tr><td>Optional parameter not supported - Maximum Distance.</td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E32</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_CIRCMODE_VALUE_NOT_SUPPORTED</code></td></tr>
<tr><td>Optional parameter value not supported - CircMode.</td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E33</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_IX_NOT_SUPPORTED</code></td></tr>
<tr><td>Optional parameter not supported - IX.</td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E34</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_IY_NOT_SUPPORTED</code></td></tr>
<tr><td>Optional parameter not supported - IY.</td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E35</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_IZ_NOT_SUPPORTED</code></td></tr>
<tr><td>Optional parameter not supported - IZ.</td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E36</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_RX_NOT_SUPPORTED</code></td></tr>
<tr><td>Optional parameter not supported - RX.</td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E37</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_RY_NOT_SUPPORTED</code></td></tr>
<tr><td>Optional parameter not supported - RY.</td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E38</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_RZ_NOT_SUPPORTED</code></td></tr>
<tr><td>Optional parameter not supported - RZ.</td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
<tr><td rowspan="2"><code>16#8E39</code></td><td colspan="2"><code>ERR_OPTIONAL_PARAM_INCREMENTAL_JOG_NOT_SUPPORTED</code></td></tr>
<tr><td>Optional parameter not supported - IncrementalJog.</td><td>This robot does not support the value. Leave the parameter at its default or use a value the robot supports (see its vendor page).</td></tr>
</table>

## Command not possible

<a id="command"></a>

The command as a whole cannot be executed now: not implemented by the robot, a second instance not
allowed, the wrong sequence, local operation mode.

<table>
<tr><th width="80">Code</th><th width="340">Meaning</th><th width="369">What to do</th></tr>
<tr><td rowspan="2"><code>16#8F04</code></td><td colspan="2"><code>ERR_EMITTER_ID_MUST_NOT_BE_ZERO</code></td></tr>
<tr><td><i>Server:</i> Specified Emitter ID must not be 0.<br><i>blocks with "EmitterID"</i></td><td>A trigger function needs an <code>EmitterID</code> &gt; 0.</td></tr>
<tr><td rowspan="2"><code>16#8F10</code></td><td colspan="2"><code>ERR_INVALID_PARAM_EXECUTION_MODE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - Execution mode.<br><i>all blocks</i></td><td>The execution mode is not allowed for this command. Check <code>ProcessingMode</code>.</td></tr>
<tr><td rowspan="2"><code>16#8F11</code></td><td colspan="2"><code>ERR_CMD_NOT_IMPLEMENTED</code></td></tr>
<tr><td><i>Server:</i> Command not implemented.<br><i>all blocks</i></td><td>The robot does not implement this command, although it may report it. Use another block; tell the vendor.</td></tr>
<tr><td rowspan="2"><code>16#8F12</code></td><td colspan="2"><code>ERR_CMD_ONLY_ONE_INSTANCE_ALLOWED</code></td></tr>
<tr><td><i>Server:</i> Only one instance of this command is allowed.<br><i>"EnableRobot", "GroupJog", "ReturnToPrimary", "ExchangeConfig"</i></td><td>Only one instance of this command may run (EnableRobot, GroupJog, ReturnToPrimary, ExchangeConfiguration). Use one block instance and wait until the old command has ended; after a disable some robots need a short pause.</td></tr>
<tr><td rowspan="2"><code>16#8F13</code></td><td colspan="2"><code>ERR_CMD_REQUIRES_INTERRUPT_OR_IDLE_STATE</code></td></tr>
<tr><td><i>Server:</i> Command requires an active interrupt or idle state to be executed.<br><i>"GroupJog", "ReturnToPrimary"</i></td><td>Interrupt the motion (GroupInterrupt) or wait until the robot is idle, then jog or return.</td></tr>
<tr><td rowspan="2"><code>16#8F14</code></td><td colspan="2"><code>ERR_CMD_NOT_ALLOWED_DURING_ACTIVE_INTERRUPT</code></td></tr>
<tr><td><i>Server:</i> Command cannot be executed during active interrupt.<br><i>"ReturnToPrimary"</i></td><td>ReturnToPrimary is not possible while the interrupt is still in progress. Wait until the robot stands.</td></tr>
<tr><td rowspan="2"><code>16#8F15</code></td><td colspan="2"><code>ERR_SECONDARY_SEQUENCE_BLOCKED_BY_CMD</code></td></tr>
<tr><td><i>Server:</i> Secondary sequence is blocked by command (e.g. GroupJog, ReturnToPrimary). No other commands may be buffered in secondary sequence All commands processed in secondary sequence.</td><td>GroupJog or ReturnToPrimary occupies the secondary sequence. End it first.</td></tr>
<tr><td rowspan="2"><code>16#8F16</code></td><td colspan="2"><code>ERR_SECONDARY_SEQUENCE_NOT_ACTIVE</code></td></tr>
<tr><td><i>Server:</i> The secondary sequence is not active. Commands may only be buffered in this sequence if it is active.<br><i>blocks with "SequenceFlag"</i></td><td>Switch to the secondary sequence first (GroupInterrupt, then a command of the secondary sequence or SetSequence).</td></tr>
<tr><td rowspan="2"><code>16#8F17</code></td><td colspan="2"><code>ERR_SECONDARY_SEQUENCE_NOT_EMPTY</code></td></tr>
<tr><td><i>Server:</i> Secondary sequence is not empty. The command requires the secondary sequence to be empty.<br><i>"GroupJog", "ReturnToPrimary"</i></td><td>Wait until the commands of the secondary sequence have ended.</td></tr>
<tr><td rowspan="2"><code>16#8F18</code></td><td colspan="2"><code>ERR_TRANSACTION_NOT_POSSIBLE_IN_STATE_MACHINE</code></td></tr>
<tr><td><i>Server:</i> Transaction not possible in the state machine.<br><i>all blocks</i></td><td>The robot cannot take this command in its current state. Check the state (enabled, sequence, error) and the order of your commands.</td></tr>
<tr><td rowspan="2"><code>16#8F19</code></td><td colspan="2"><code>ERR_CMD_NOT_POSSIBLE_BY_OP_MODE_LOCAL</code></td></tr>
<tr><td><i>Server:</i> Cannot execute command because current operation mode is local.<br><i>that are not available in local modes</i></td><td>The robot is in a local operation mode. Select an <i>External</i> mode at the robot.</td></tr>
<tr><td rowspan="2"><code>16#8F20</code></td><td colspan="2"><code>ERR_CMD_TYPE_OUT_OF_RANGE</code></td></tr>
<tr><td><i>Server:</i> Command type out of range.<br><i>all blocks</i></td><td>The robot does not know this command type. Check the SRCI version of the robot.</td></tr>
<tr><td rowspan="2"><code>16#8F21</code></td><td colspan="2"><code>ERR_CMD_NOT_POSSIBLE_DURING_CALL_SUB_PROGRAM</code></td></tr>
<tr><td><i>Server:</i> Execution of this CMD is not possible while CallSubprogram is in progress in the sequence.<br><i>"SetSequence", "GroupJog"</i></td><td>A subprogram runs in the sequence. Wait for its end before SetSequence or GroupJog.</td></tr>
<tr><td rowspan="2"><code>16#8F36</code></td><td colspan="2"><code>ERR_OPERATION_NOT_POSSIBLE_SEE_LOG</code></td></tr>
<tr><td><i>Server:</i> Operation not possible. See MessageLog for further information.<br><i>all blocks</i></td><td>The robot refused the operation; the message log tells why.</td></tr>
<tr><td rowspan="2"><code>16#8FFF</code></td><td colspan="2"><code>ERR_INTERNAL_ERROR_DURING_CMD</code></td></tr>
<tr><td><i>Server:</i> An RC internal error occurred during execution of this command. Check the message log for additional information.<br><i>all blocks</i></td><td>The robot had an internal error during the command. Read the message log; contact the vendor if it repeats.</td></tr>
</table>

## Internal errors of the robot interpreter

<a id="internal"></a>

The robot interpreter could not decode or manage a command. These point to a problem in the
interface (telegram content, command register) rather than in your program; note the code and the
message log and contact the robot vendor if it repeats.

<table>
<tr><th width="80">Code</th><th width="340">Meaning</th><th width="369">What to do</th></tr>
<tr><td rowspan="2"><code>16#9A01</code></td><td colspan="2"><code>ERR_INTERNAL_ERROR</code></td></tr>
<tr><td><i>Server:</i> Internal error.</td><td>The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats.</td></tr>
<tr><td rowspan="2"><code>16#9A02</code></td><td colspan="2"><code>ERR_DESERIALIZE_ERROR</code></td></tr>
<tr><td><i>Server:</i> Internal error in deserialize.</td><td>The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats.</td></tr>
<tr><td rowspan="2"><code>16#9A03</code></td><td colspan="2"><code>ERR_CMD_ID_OUT_OF_RANGE</code></td></tr>
<tr><td><i>Server:</i> CMD ID out of range 1.ACR_Length.</td><td>The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats.</td></tr>
<tr><td rowspan="2"><code>16#9A04</code></td><td colspan="2"><code>ERR_FRAGMENT_LENGTH_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid fragment length.</td><td>The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats.</td></tr>
<tr><td rowspan="2"><code>16#9A05</code></td><td colspan="2"><code>ERR_CMD_PRIORITY_CHANGED</code></td></tr>
<tr><td><i>Server:</i> Command priority or type changed during runtime.</td><td>The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats.</td></tr>
<tr><td rowspan="2"><code>16#9A06</code></td><td colspan="2"><code>ERR_TRIED_TO_RESET_NONEMPTY_ACR_REGISTER</code></td></tr>
<tr><td><i>Server:</i> Tried to reset a non-empty ACR entry.</td><td>The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats.</td></tr>
<tr><td rowspan="2"><code>16#9A07</code></td><td colspan="2"><code>ERR_SEQUENCE_PAYLOAD_INVALID_LENGTH</code></td></tr>
<tr><td><i>Server:</i> Error: Invalid Sequence payload length (e.g., sequence payload length is specified 999 even if telegram length is only 100.).</td><td>The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats.</td></tr>
<tr><td rowspan="2"><code>16#9A08</code></td><td colspan="2"><code>ERR_ACTION_BYTE_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid ActionByte.</td><td>The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats.</td></tr>
<tr><td rowspan="2"><code>16#9A09</code></td><td colspan="2"><code>ERR_CMD_PAYLOAD_LENGTH_INVALID</code></td></tr>
<tr><td><i>Server:</i> Invalid Command payload length.</td><td>The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats.</td></tr>
<tr><td rowspan="2"><code>16#9A10</code></td><td colspan="2"><code>ERR_CMD_PAYLOAD_POINTER_INVALID</code></td></tr>
<tr><td><i>Server:</i> Error: Invalid Command payload pointer (e.g., Out of bounds).</td><td>The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats.</td></tr>
<tr><td rowspan="2"><code>16#9A14</code></td><td colspan="2"><code>ERR_EXEC_MODE_CHANGE_ILLEGAL</code></td></tr>
<tr><td><i>Server:</i> Illegal Execution Mode change.</td><td>The robot interpreter could not process the telegram. Note the code and the message log; reinitialize the RobotTask; contact the vendor if it repeats.</td></tr>
</table>

## Warnings

<a id="warnings"></a>

The command was executed, but something needs attention.

<table>
<tr><th width="80">Code</th><th width="340">Meaning</th><th width="369">What to do</th></tr>
<tr><td rowspan="2"><code>16#7001</code></td><td colspan="2"><code>WARN_ACYCLIC_RANGE_PLC_TO_ROB_VERY_SMALL</code></td></tr>
<tr><td><i>Client:</i> Acyclic range client to server very small.</td><td>The telegram leaves little room for commands; large commands need several cycles. Consider a longer telegram.</td></tr>
<tr><td rowspan="2"><code>16#7002</code></td><td colspan="2"><code>WARN_ACYCLIC_RANGE_ROB_TO_PLC_VERY_SMALL</code></td></tr>
<tr><td><i>Client:</i> Acyclic range server to client very small.</td><td>The telegram leaves little room for responses. Consider a longer telegram.</td></tr>
<tr><td rowspan="2"><code>16#7003</code></td><td colspan="2"><code>WARN_TELEGRAM_NO_CHANGED_DURING_OPERATION</code></td></tr>
<tr><td><i>Client:</i> Telegram number was changed during operation.</td><td>The telegram configuration changed while connected. Reinitialize the RobotTask.</td></tr>
<tr><td rowspan="2"><code>16#7005</code></td><td colspan="2"><code>WARN_SAVE_TOOL_FAILED</code></td></tr>
<tr><td><i>Client:</i> Save Tool locally failed. Index not available in user data.</td><td>The robot sent data for an index the PLC array does not have. Increase the array (library parameter <code>…_MAX</code>).</td></tr>
<tr><td rowspan="2"><code>16#7006</code></td><td colspan="2"><code>WARN_SAVE_FRAME_FAILED</code></td></tr>
<tr><td><i>Client:</i> Save Frame locally failed. Index not available in user data.</td><td>The robot sent data for an index the PLC array does not have. Increase the array (library parameter <code>…_MAX</code>).</td></tr>
<tr><td rowspan="2"><code>16#7007</code></td><td colspan="2"><code>WARN_SAVE_LOAD_FAILED</code></td></tr>
<tr><td><i>Client:</i> Save Load locally failed. Index not available in user data.</td><td>The robot sent data for an index the PLC array does not have. Increase the array (library parameter <code>…_MAX</code>).</td></tr>
<tr><td rowspan="2"><code>16#7008</code></td><td colspan="2"><code>WARN_SAVE_WORKAREA_FAILED</code></td></tr>
<tr><td><i>Client:</i> Save WorkArea locally failed. Index not available in user data.</td><td>The robot sent data for an index the PLC array does not have. Increase the array (library parameter <code>…_MAX</code>).</td></tr>
<tr><td rowspan="2"><code>16#7009</code></td><td colspan="2"><code>WARN_TOOL_DATA_ARRAY_NOT_START_AT_ZERO</code></td></tr>
<tr><td><i>Client:</i> Array of tool data supplied to RobotTask does not start at 0.</td><td>The data array handed to the RobotTask must start at index 0.</td></tr>
<tr><td rowspan="2"><code>16#7010</code></td><td colspan="2"><code>WARN_TOOL_DATA_ARRAY_TOO_SHORT</code></td></tr>
<tr><td><i>Client:</i> Array of tool data supplied to RobotTask must be longer than the number of tools on the RC.</td><td>The data array is shorter than the data on the robot. Increase it (library parameter <code>…_MAX</code>).</td></tr>
<tr><td rowspan="2"><code>16#7011</code></td><td colspan="2"><code>WARN_TOOL_DATA_SYNC_MODE_INVALID</code></td></tr>
<tr><td><i>Client:</i> Tool data sync mode is invalid.</td><td>The synchronization mode of this data set is not allowed here (e.g. <code>AUTOMATIC</code> during the start-up); the data set is not compared. Choose a valid mode.</td></tr>
<tr><td rowspan="2"><code>16#7012</code></td><td colspan="2"><code>WARN_TOOL_NUMBER_SYNC_ERROR</code></td></tr>
<tr><td><i>Client:</i> Error Sync with Tool "NUMBER" (Please Enter a valid SyncMode).</td><td>The data differ and the mode does not say which side wins. Choose <code>CLIENT_TO_SERVER</code> or <code>SERVER_TO_CLIENT</code>.</td></tr>
<tr><td rowspan="2"><code>16#7013</code></td><td colspan="2"><code>WARN_TOOL_SYNC_BOTH_SIDES_CHANGED</code></td></tr>
<tr><td><i>Client:</i> Error Sync Data changed in both Sides with Tool "NUMBER" (Please Enter a valid SyncMode).</td><td>The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again.</td></tr>
<tr><td rowspan="2"><code>16#7015</code></td><td colspan="2"><code>WARN_FRAME_DATA_ARRAY_NOT_START_AT_ZERO</code></td></tr>
<tr><td><i>Client:</i> Array of frame data supplied to RobotTask does not start at 0.</td><td>The data array handed to the RobotTask must start at index 0.</td></tr>
<tr><td rowspan="2"><code>16#7016</code></td><td colspan="2"><code>WARN_FRAME_DATA_ARRAY_TOO_SHORT</code></td></tr>
<tr><td><i>Client:</i> Array of frame data supplied to RobotTask must be longer than the number of frames on the RC.</td><td>The data array is shorter than the data on the robot. Increase it (library parameter <code>…_MAX</code>).</td></tr>
<tr><td rowspan="2"><code>16#7017</code></td><td colspan="2"><code>WARN_FRAME_DATA_SYNC_MODE_INVALID</code></td></tr>
<tr><td><i>Client:</i> Frame data sync mode is invalid.</td><td>The synchronization mode of this data set is not allowed here (e.g. <code>AUTOMATIC</code> during the start-up); the data set is not compared. Choose a valid mode.</td></tr>
<tr><td rowspan="2"><code>16#7018</code></td><td colspan="2"><code>WARN_FRAME_NUMBER_SYNC_ERROR</code></td></tr>
<tr><td><i>Client:</i> Error Sync with Frame "NUMBER" (Please Enter a valid SyncMode).</td><td>The data differ and the mode does not say which side wins. Choose <code>CLIENT_TO_SERVER</code> or <code>SERVER_TO_CLIENT</code>.</td></tr>
<tr><td rowspan="2"><code>16#7019</code></td><td colspan="2"><code>WARN_FRAME_SYNC_BOTH_SIDES_CHANGED</code></td></tr>
<tr><td><i>Client:</i> Error Sync Data changed in both Sides with Frame "NUMBER" (Please Enter a valid SyncMode).</td><td>The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again.</td></tr>
<tr><td rowspan="2"><code>16#7021</code></td><td colspan="2"><code>WARN_LOAD_DATA_ARRAY_NOT_START_AT_ZERO</code></td></tr>
<tr><td><i>Client:</i> Array of load data supplied to RobotTask does not start at 0.</td><td>The data array handed to the RobotTask must start at index 0.</td></tr>
<tr><td rowspan="2"><code>16#7022</code></td><td colspan="2"><code>WARN_LOAD_DATA_ARRAY_TOO_SHORT</code></td></tr>
<tr><td><i>Client:</i> Array of load data supplied to RobotTask must be longer than the number of tools on the RC.</td><td>The data array is shorter than the data on the robot. Increase it (library parameter <code>…_MAX</code>).</td></tr>
<tr><td rowspan="2"><code>16#7023</code></td><td colspan="2"><code>WARN_LOAD_DATA_SYNC_MODE_INVALID</code></td></tr>
<tr><td><i>Client:</i> Load data sync mode is invalid.</td><td>The synchronization mode of this data set is not allowed here (e.g. <code>AUTOMATIC</code> during the start-up); the data set is not compared. Choose a valid mode.</td></tr>
<tr><td rowspan="2"><code>16#7024</code></td><td colspan="2"><code>WARN_LOAD_NUMBER_SYNC_ERROR</code></td></tr>
<tr><td><i>Client:</i> Error Sync with Load "NUMBER" (Please Enter a valid SyncMode).</td><td>The data differ and the mode does not say which side wins. Choose <code>CLIENT_TO_SERVER</code> or <code>SERVER_TO_CLIENT</code>.</td></tr>
<tr><td rowspan="2"><code>16#7025</code></td><td colspan="2"><code>WARN_LOAD_SYNC_BOTH_SIDES_CHANGED</code></td></tr>
<tr><td><i>Client:</i> Error Sync Data changed in both Sides with Load "NUMBER" (Please Enter a valid SyncMode).</td><td>The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again.</td></tr>
<tr><td rowspan="2"><code>16#7027</code></td><td colspan="2"><code>WARN_WORK_AREA_ARRAY_NOT_START_AT_ZERO</code></td></tr>
<tr><td><i>Client:</i> Array of workarea data supplied to RobotTask does not start at 0.</td><td>The data array handed to the RobotTask must start at index 0.</td></tr>
<tr><td rowspan="2"><code>16#7028</code></td><td colspan="2"><code>WARN_WORK_AREA_ARRAY_TOO_SHORT</code></td></tr>
<tr><td><i>Client:</i> Array of workarea data supplied to RobotTask must be longer than the number of tools on the RC.</td><td>The data array is shorter than the data on the robot. Increase it (library parameter <code>…_MAX</code>).</td></tr>
<tr><td rowspan="2"><code>16#7029</code></td><td colspan="2"><code>WARN_WORK_AREA_SYNC_MODE_INVALID</code></td></tr>
<tr><td><i>Client:</i> Workarea data sync mode is invalid.</td><td>The synchronization mode of this data set is not allowed here (e.g. <code>AUTOMATIC</code> during the start-up); the data set is not compared. Choose a valid mode.</td></tr>
<tr><td rowspan="2"><code>16#7030</code></td><td colspan="2"><code>WARN_WORK_AREA_NUMBER_SYNC_ERROR</code></td></tr>
<tr><td><i>Client:</i> Error Sync with WorkArea "NUMBER" (Please Enter a valid SyncMode).</td><td>The data differ and the mode does not say which side wins. Choose <code>CLIENT_TO_SERVER</code> or <code>SERVER_TO_CLIENT</code>.</td></tr>
<tr><td rowspan="2"><code>16#7031</code></td><td colspan="2"><code>WARN_WORK_AREA_SYNC_BOTH_SIDES_CHANGED</code></td></tr>
<tr><td><i>Client:</i> Error Sync Data changed in both Sides with WorkArea "NUMBER" (Please Enter a valid SyncMode).</td><td>The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again.</td></tr>
<tr><td rowspan="2"><code>16#7033</code></td><td colspan="2"><code>WARN_SW_LIMITS_SYNC_MODE_INVALID</code></td></tr>
<tr><td><i>Client:</i> Software limits data sync mode is invalid.</td><td>The synchronization mode of this data set is not allowed here (e.g. <code>AUTOMATIC</code> during the start-up); the data set is not compared. Choose a valid mode.</td></tr>
<tr><td rowspan="2"><code>16#7034</code></td><td colspan="2"><code>WARN_SW_LIMITS_SYNC_ERROR</code></td></tr>
<tr><td><i>Client:</i> Error Sync with Software Limits (Please Enter a valid SyncMode).</td><td>The data differ and the mode does not say which side wins. Choose <code>CLIENT_TO_SERVER</code> or <code>SERVER_TO_CLIENT</code>.</td></tr>
<tr><td rowspan="2"><code>16#7035</code></td><td colspan="2"><code>WARN_SW_LIMITS_SYNC_BOTH_SIDES_CHANGED</code></td></tr>
<tr><td><i>Client:</i> Error Sync Data changed in both Sides with Software Limits (Please Enter a valid SyncMode).</td><td>The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again.</td></tr>
<tr><td rowspan="2"><code>16#7037</code></td><td colspan="2"><code>WARN_DEFAULT_DYNAMICS_SYNC_MODE_INVALID</code></td></tr>
<tr><td><i>Client:</i> Default dynamics data sync mode is invalid.</td><td>The synchronization mode of this data set is not allowed here (e.g. <code>AUTOMATIC</code> during the start-up); the data set is not compared. Choose a valid mode.</td></tr>
<tr><td rowspan="2"><code>16#7038</code></td><td colspan="2"><code>WARN_DEFAULT_DYNAMICS_SYNC_ERROR</code></td></tr>
<tr><td><i>Client:</i> Error Sync with Default Dynamics (Please Enter a valid SyncMode).</td><td>The data differ and the mode does not say which side wins. Choose <code>CLIENT_TO_SERVER</code> or <code>SERVER_TO_CLIENT</code>.</td></tr>
<tr><td rowspan="2"><code>16#7039</code></td><td colspan="2"><code>WARN_DEFAULT_DYNAMICS_SYNC_BOTH_SIDES_CHANGED</code></td></tr>
<tr><td><i>Client:</i> Error Sync Data changed in both Sides with Default Dynamics (Please Enter a valid SyncMode).</td><td>The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again.</td></tr>
<tr><td rowspan="2"><code>16#7041</code></td><td colspan="2"><code>WARN_REFERENCE_DYNAMICS_SYNC_MODE_INVALID</code></td></tr>
<tr><td><i>Client:</i> Reference dynamics data sync mode is invalid.</td><td>The synchronization mode of this data set is not allowed here (e.g. <code>AUTOMATIC</code> during the start-up); the data set is not compared. Choose a valid mode.</td></tr>
<tr><td rowspan="2"><code>16#7042</code></td><td colspan="2"><code>WARN_REFERENCE_DYNAMICS_SYNC_ERROR</code></td></tr>
<tr><td><i>Client:</i> Error Sync with Reference Dynamics (Please Enter a valid SyncMode).</td><td>The data differ and the mode does not say which side wins. Choose <code>CLIENT_TO_SERVER</code> or <code>SERVER_TO_CLIENT</code>.</td></tr>
<tr><td rowspan="2"><code>16#7043</code></td><td colspan="2"><code>WARN_REFERENCE_DYNAMICS_SYNC_BOTH_SIDES_CHANGED</code></td></tr>
<tr><td><i>Client:</i> Error Sync Data changed in both Sides with Reference Dynamics (Please Enter a valid SyncMode).</td><td>The data were changed on both sides. Decide which side wins and set the mode accordingly, or write the data again.</td></tr>
<tr><td rowspan="2"><code>16#7044</code></td><td colspan="2"><code>WARN_TOOL_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD</code></td></tr>
<tr><td><i>Client:</i> Synchronization of tool is not possible due to error in the read or write tool cmd. See dedicated message log entry for more information.</td><td>Reading or writing the data failed; the message of that command tells why (often a value the robot refuses).</td></tr>
<tr><td rowspan="2"><code>16#7045</code></td><td colspan="2"><code>WARN_FRAME_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD</code></td></tr>
<tr><td><i>Client:</i> Synchronization of frame is not possible due to error in the read or write frame cmd. See dedicated message log entry for more information.</td><td>Reading or writing the data failed; the message of that command tells why (often a value the robot refuses).</td></tr>
<tr><td rowspan="2"><code>16#7046</code></td><td colspan="2"><code>WARN_LOAD_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD</code></td></tr>
<tr><td><i>Client:</i> Synchronization of load is not possible due to error in the read or write load cmd. See dedicated message log entry for more information.</td><td>Reading or writing the data failed; the message of that command tells why (often a value the robot refuses).</td></tr>
<tr><td rowspan="2"><code>16#7047</code></td><td colspan="2"><code>WARN_SW_LIMITS_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD</code></td></tr>
<tr><td><i>Client:</i> Synchronization of swLimits is not possible due to error in the read or write swLimits cmd. See dedicated message log entry for more information.</td><td>Reading or writing the data failed; the message of that command tells why (often a value the robot refuses).</td></tr>
<tr><td rowspan="2"><code>16#7048</code></td><td colspan="2"><code>WARN_REFERENCE_DYNAMICS_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD</code></td></tr>
<tr><td><i>Client:</i> Synchronization of referenceDynamics is not possible due to error in the read or write referenceDynamics cmd. See dedicated message log entry for more information.</td><td>Reading or writing the data failed; the message of that command tells why (often a value the robot refuses).</td></tr>
<tr><td rowspan="2"><code>16#7049</code></td><td colspan="2"><code>WARN_DEFAULT_DYNAMICS_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD</code></td></tr>
<tr><td><i>Client:</i> Synchronization of defaultDynamics is not possible due to error in the read or write defaultDynamics cmd. See dedicated message log entry for more information.</td><td>Reading or writing the data failed; the message of that command tells why (often a value the robot refuses).</td></tr>
<tr><td rowspan="2"><code>16#7050</code></td><td colspan="2"><code>WARN_LEGACY_SRCI_ENCODING</code></td></tr>
<tr><td><i>Client:</i> Using the legacy SRCI version encoding. It will not be compatible with the newest RC interpreter versions.</td><td>The robot uses an old version encoding. Update the robot interpreter if possible.</td></tr>
<tr><td rowspan="2"><code>16#7051</code></td><td colspan="2"><code>WARN_INVALID_ROBOT_STATE_MULTIPLE_CMDS_ACTIVE</code></td></tr>
<tr><td>Invalid state of the robot (more than 1 CMD active).</td><td>The robot reports several active commands where one is expected. Check the message log.</td></tr>
<tr><td rowspan="2"><code>16#7052</code></td><td colspan="2"><code>WARN_WORK_AREA_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD</code></td></tr>
<tr><td><i>Client:</i> Synchronization of workarea is not possible due to error in the read or write load cmd. See dedicated message log entry for more information.</td><td>Reading or writing the data failed; the message of that command tells why (often a value the robot refuses).</td></tr>
<tr><td rowspan="2"><code>16#7301</code></td><td colspan="2"><code>WARN_HIGHPRIORITY_IGNORED_SEQ_MODE</code></td></tr>
<tr><td><i>Client:</i> HighPriority Input is ignored when a sequential ProcessingMode is selected.<br><i>"WriteDigitalOutputs", "WriteIntegers", "WriteReals", "WriteAnalogOutputs"</i></td><td><code>HighPriority</code> has no effect for a command in a sequence; it was ignored.</td></tr>
<tr><td rowspan="2"><code>16#7303</code></td><td colspan="2"><code>WARN_CYCLIC_DATA_DISABLED_STILL_ACTIVE</code></td></tr>
<tr><td><i>Client:</i> Optional Cyclic data was disabled by the user but is still enabled until reinitialization of RobotTask.<br><i>"ReadActualPositionCyclic"</i></td><td>The optional cyclic data stay active until the RobotTask is initialized again.</td></tr>
<tr><td rowspan="2"><code>16#7605</code></td><td colspan="2"><code>WARN_ACR_FREE_ENTRIES_LOW</code></td></tr>
<tr><td><i>Client:</i> Number of free entries in the ACR is running out.<br><i>all blocks</i></td><td>The command register is almost full. Reset blocks that are done; keep fewer commands running at once.</td></tr>
<tr><td rowspan="2"><code>16#7606</code></td><td colspan="2"><code>WARN_PARAM_CHANGE_NOT_POSSIBLE_DEACTIVATE_FIRST_CTX</code></td></tr>
<tr><td>Change of parameters relevant to the execution context (e.g. ProcessingMode, SequenceFlag) is not possible. Deactivate first.</td><td><code>ProcessingMode</code> / <code>SequenceFlag</code> cannot change while the command is active. Deactivate it, then change.</td></tr>
<tr><td rowspan="2"><code>16#7607</code></td><td colspan="2"><code>WARN_PARAM_CHANGE_NOT_POSSIBLE_DEACTIVATE_FIRST</code></td></tr>
<tr><td>Change of parameters is not possible. Deactivate first.</td><td>Parameters cannot change while the command is active. Deactivate it, then change.</td></tr>
<tr><td rowspan="2"><code>16#7A01</code></td><td colspan="2"><code>WARN_ACR_ALMOST_FULL</code></td></tr>
<tr><td><i>Server:</i> The ACR is almost full. Filling it completely disables the robot. Make sure to limit the number of commands in the system.</td><td>The command register of the robot is almost full; when it is full, the robot is disabled. Keep fewer commands running at once.</td></tr>
<tr><td rowspan="2"><code>16#7C03</code></td><td colspan="2"><code>WARN_FRAME_USED_IN_SEQUENCE</code></td></tr>
<tr><td><i>Server:</i> The Frame is currently used in the sequence.<br><i>"WriteFrameData"</i></td><td>The frame is used by buffered motions; they may still use the old values. Write frames while no motion uses them.</td></tr>
<tr><td rowspan="2"><code>16#7C04</code></td><td colspan="2"><code>WARN_TOOL_USED_IN_SEQUENCE</code></td></tr>
<tr><td><i>Server:</i> The Tool is currently used in the sequence.<br><i>"WriteToolData"</i></td><td>The tool is used by buffered motions; they may still use the old values.</td></tr>
<tr><td rowspan="2"><code>16#7C06</code></td><td colspan="2"><code>WARN_LOAD_USED_IN_SEQUENCE</code></td></tr>
<tr><td><i>Server:</i> The Load is currently used in the sequence.<br><i>"WriteLoadData"</i></td><td>The load is used by buffered motions; they may still use the old values.</td></tr>
<tr><td rowspan="2"><code>16#7C08</code></td><td colspan="2"><code>WARN_HOLD_TO_RUN_REQUIRES_MOTION_IN_SEQUENCE</code></td></tr>
<tr><td>HoldToRun not possible. One motion command must be in the sequence when HoldToRun is activated.</td><td>HoldToRun has no effect without a motion in the sequence. Send the motion first.</td></tr>
<tr><td rowspan="2"><code>16#7C12</code></td><td colspan="2"><code>WARN_TRIGGER_EVENT_WITHOUT_ASSOCIATED_ACTION</code></td></tr>
<tr><td>Trigger event was emitted but no associated Action exists for specified EmitterID.</td><td>A trigger fired, but no command listens to its <code>EmitterID</code>. Check the <code>ListenerID</code> of the action.</td></tr>
<tr><td rowspan="2"><code>16#7C13</code></td><td colspan="2"><code>WARN_TRIGGER_MODE2_NOT_SUPPORTED_FOR_ALL_MOVES</code></td></tr>
<tr><td>Trigger Mode 2 (Distance in mm) is not possible for all move commands (e.g. MoveAxes).</td><td>A distance trigger in mm is not possible for every motion (e.g. axis motions). Use a time or percent trigger there.</td></tr>
<tr><td rowspan="2"><code>16#7C14</code></td><td colspan="2"><code>WARN_MONITORING_DOES_NOT_APPLY_TO_BUFFERED_CMDS</code></td></tr>
<tr><td><i>Server:</i> The monitoring does not apply to motion CMDs which are already buffered.<br><i>"SetTriggerMotion"</i></td><td>The monitoring applies only to motions sent after it. Start it before the motions.</td></tr>
<tr><td rowspan="2"><code>16#7C15</code></td><td colspan="2"><code>WARN_SAFE_REFERENCING_VELOCITY_REDUCED</code></td></tr>
<tr><td>Motion velocity is reduced as Safe Referencing is required.</td><td>The robot moves slower until the safe referencing is done. Run <a href="FunctionBlocks-Additional-MC_SafeReferencingFB">MC_SafeReferencingFB</a>.</td></tr>
<tr><td rowspan="2"><code>16#7C16</code></td><td colspan="2"><code>WARN_SAFE_REFERENCING_ADDITIONAL_STEPS_REQUIRED</code></td></tr>
<tr><td>Additional steps are required to complete the SafeReferencing. Check the MessageLog for further information.</td><td>The safe referencing needs more steps. The message log tells which.</td></tr>
</table>

## Information

<a id="infos"></a>

Events reported for information, e.g. a change of the operation mode or a command that was
interrupted by the state of the robot.

<table>
<tr><th width="80">Code</th><th width="736">Meaning</th></tr>
<tr><td rowspan="2"><code>16#FF</code></td><td colspan="1"><code>INFO_RESET_WARNINGS_BY_INTERNAL_CODE</code></td></tr>
<tr><td><i>Server:</i> Internal code used to reset warnings.<br><i>all blocks</i></td></tr>
<tr><td rowspan="2"><code>16#6001</code></td><td colspan="1"><code>INFO_LIFESIGN_TIMEOUT_TO_SMALL_AND_SET_TO_10MS</code></td></tr>
<tr><td><i>Client:</i> Lifesign smaller than lower limit. It has been increased to 10ms.</td></tr>
<tr><td rowspan="2"><code>16#6002</code></td><td colspan="1"><code>INFO_RECV_EXT_CART_POS_NOT_USABLE_WITH_RECV_CART_POS</code></td></tr>
<tr><td><i>Client:</i> ReceiveExtendedCartesianPosition cannot be used without ReceiveCartesianPos. RecCarPos is automatically activated.</td></tr>
<tr><td rowspan="2"><code>16#6003</code></td><td colspan="1"><code>INFO_RECV_EXT_JOINT_POS_NOT_USABLE_WITH_RECV_JOINT_POS</code></td></tr>
<tr><td><i>Client:</i> ReceiveExtendedJointPosition cannot be used without ReceiveJointPosition. RecJointPos is automatically activated.</td></tr>
<tr><td rowspan="2"><code>16#6014</code></td><td colspan="1"><code>INFO_SYNC_TOOL_DATA_DISABLED</code></td></tr>
<tr><td><i>Client:</i> Synchronization of tool data is disabled, and the data is different on the RC. Tool = "NUMBER" (Please Enter a valid SyncMode).</td></tr>
<tr><td rowspan="2"><code>16#6015</code></td><td colspan="1"><code>INFO_CHANGE_TOOL_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED</code></td></tr>
<tr><td><i>Client:</i> Change the Syncmode to Negative only works on Startup with PLC (TOOL).</td></tr>
<tr><td rowspan="2"><code>16#6020</code></td><td colspan="1"><code>INFO_SYNC_FRAME_DATA_DISABLED</code></td></tr>
<tr><td><i>Client:</i> Synchronization of frame data is disabled, and the data is different on the RC. Frame = "NUMBER" (Please Enter a valid SyncMode).</td></tr>
<tr><td rowspan="2"><code>16#6021</code></td><td colspan="1"><code>INFO_CHANGE_FRAME_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED</code></td></tr>
<tr><td><i>Client:</i> Change the Syncmode to Negative only works on Startup with PLC (FRAME).</td></tr>
<tr><td rowspan="2"><code>16#6026</code></td><td colspan="1"><code>INFO_SYNC_LOAD_DATA_DISABLED</code></td></tr>
<tr><td><i>Client:</i> Synchronization of load data is disabled, and the data is different on the RC. Load = "NUMBER" (Please Enter a valid SyncMode).</td></tr>
<tr><td rowspan="2"><code>16#6027</code></td><td colspan="1"><code>INFO_CHANGE_LOAD_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED</code></td></tr>
<tr><td><i>Client:</i> Change the Syncmode to Negative only works on Startup with PLC (LOAD).</td></tr>
<tr><td rowspan="2"><code>16#6032</code></td><td colspan="1"><code>INFO_SYNC_WORK_AREA_DISABLED</code></td></tr>
<tr><td><i>Client:</i> Synchronization of work area data is disabled, and the data is different on the RC. WorkArea = "NUMBER" (Please Enter a valid SyncMode).</td></tr>
<tr><td rowspan="2"><code>16#6033</code></td><td colspan="1"><code>INFO_CHANGE_WORK_AREA_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED</code></td></tr>
<tr><td><i>Client:</i> Change the Syncmode to Negative only works on Startup with PLC (WORKAREA).</td></tr>
<tr><td rowspan="2"><code>16#6036</code></td><td colspan="1"><code>INFO_SYNC_SWLIMIT_DISABLED</code></td></tr>
<tr><td><i>Client:</i> Synchronization of Software Limits data is disabled, and the data is different on the RC.</td></tr>
<tr><td rowspan="2"><code>16#6037</code></td><td colspan="1"><code>INFO_CHANGE_SWLIMITS_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED</code></td></tr>
<tr><td><i>Client:</i> Change the Syncmode to Negative only works on Startup with PLC (SW LIMITS).</td></tr>
<tr><td rowspan="2"><code>16#6040</code></td><td colspan="1"><code>INFO_SYNC_DEFAULT_DYNAMICS_DISABLED</code></td></tr>
<tr><td><i>Client:</i> Synchronization of default dynamics data is disabled, and the data is different on the RC.</td></tr>
<tr><td rowspan="2"><code>16#6041</code></td><td colspan="1"><code>INFO_CHANGE_DEFAULT_DYNAMICS_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED</code></td></tr>
<tr><td><i>Client:</i> Change the Syncmode to Negative only works on Startup with PLC (DEFAULT DYNAMICS).</td></tr>
<tr><td rowspan="2"><code>16#6044</code></td><td colspan="1"><code>INFO_SYNC_REFERENCE_DYNAMICS_DISABLED</code></td></tr>
<tr><td><i>Client:</i> Synchronization of reference dynamics data is disabled, and the data is different on the RC.</td></tr>
<tr><td rowspan="2"><code>16#6045</code></td><td colspan="1"><code>INFO_CHANGE_REFERENCE_DYNAMICS_SYNC_MODE_TO_NEGATIVE_ONLY_AT_PLC_START_ALLOWED</code></td></tr>
<tr><td><i>Client:</i> Change the Syncmode to Negative only works on Startup with PLC (REFERENCE DYNAMICS).</td></tr>
<tr><td rowspan="2"><code>16#6650</code></td><td colspan="1"><code>INFO_CONTINUOUS_UPDATE_NOT_POSSIBLE</code></td></tr>
<tr><td>Continuous updating of parameters relevant to the execution context (e.g. ProcessingMode, SequenceFlag) is not possible.</td></tr>
<tr><td rowspan="2"><code>16#6651</code></td><td colspan="1"><code>INFO_CMD_BOUND_TO_INSTANCE_CONTINUOUS_MODE</code></td></tr>
<tr><td>ommand is bound to instance on RC while executed in continuous processing mode. Reexecution is not possible before deactivating.</td></tr>
<tr><td rowspan="2"><code>16#6652</code></td><td colspan="1"><code>INFO_CMD_BOUND_TO_INSTANCE_TRIGGER_MODE</code></td></tr>
<tr><td>Cmd bound to instance trigger mode.<br><i>is bound to instance on RC while executed in trigger-based processing mode. Reexecution is not possible before deactivating</i></td></tr>
<tr><td rowspan="2"><code>16#6A01</code></td><td colspan="1"><code>INFO_RA_DISABLED_BY_OPMODE_CHANGE</code></td></tr>
<tr><td><i>Server:</i> RA disabled due to operation mode change.</td></tr>
<tr><td rowspan="2"><code>16#6A02</code></td><td colspan="1"><code>INFO_OPERATION_MODE_CHANGED</code></td></tr>
<tr><td><i>Server:</i> Operation mode changed.</td></tr>
<tr><td rowspan="2"><code>16#6A03</code></td><td colspan="1"><code>INFO_SERVER_STATE_RESET_BY_CLIENT_REQUEST</code></td></tr>
<tr><td><i>Server:</i> The server state has been reset on client request. Client restart may be a cause.</td></tr>
<tr><td rowspan="2"><code>16#6A07</code></td><td colspan="1"><code>INFO_OVERRIDE_DECREASED_TO_PREVENT_EXEEDING_MONITORING_VELOCITY</code></td></tr>
<tr><td><i>Server:</i> The actual override has been decreased to not exceed a movement's monitoring velocity.</td></tr>
<tr><td rowspan="2"><code>16#6A13</code></td><td colspan="1"><code>INFO_EXCESSIVE_LOGGING</code></td></tr>
<tr><td><i>Server:</i> Excessive logging may degrade system performance.</td></tr>
<tr><td rowspan="2"><code>16#6C01</code></td><td colspan="1"><code>INFO_COLLISION_DETECTED</code></td></tr>
<tr><td><i>Server:</i> Collision detected.<br><i>Motion commands</i></td></tr>
<tr><td rowspan="2"><code>16#6C02</code></td><td colspan="1"><code>INFO_MOTION_ERROR</code></td></tr>
<tr><td><i>Server:</i> Error occurred during motion. Check the message buffer for more information.<br><i>Motion commands</i></td></tr>
<tr><td rowspan="2"><code>16#6C03</code></td><td colspan="1"><code>INFO_TARGET_POS_UNREACHABLE</code></td></tr>
<tr><td><i>Server:</i> Target position not reachable.<br><i>Motion commands</i></td></tr>
<tr><td rowspan="2"><code>16#6C04</code></td><td colspan="1"><code>INFO_SW_LIMITS_REACHED</code></td></tr>
<tr><td><i>Server:</i> Software limits reached.<br><i>Motion commands</i></td></tr>
<tr><td rowspan="2"><code>16#6C05</code></td><td colspan="1"><code>INFO_ABORT_BY_GROUP_STOP</code></td></tr>
<tr><td><i>Server:</i> Abortion of this command was requested by a GroupStop.<br><i>All sequence related commands</i></td></tr>
<tr><td rowspan="2"><code>16#6C06</code></td><td colspan="1"><code>INFO_ABORT_BY_MOTION_CMD</code></td></tr>
<tr><td><i>Server:</i> Abortion of this command was requested by another motion command.<br><i>All sequence related commands</i></td></tr>
<tr><td rowspan="2"><code>16#6C07</code></td><td colspan="1"><code>INFO_READ_SW_LIMITS</code></td></tr>
<tr><td><i>Server:</i> Reading the currently used software limits. Updated software limits are active after restart.<br><i>"ReadRobotSWLimits"</i></td></tr>
<tr><td rowspan="2"><code>16#6C08</code></td><td colspan="1"><code>INFO_FIRST_MOTION_REDUCED_VELOCITY</code></td></tr>
<tr><td><i>Server:</i> The first motion is executed with reduced velocity.</td></tr>
<tr><td rowspan="2"><code>16#6C09</code></td><td colspan="1"><code>INFO_NO_ACTIVE_SUBPROGRAM</code></td></tr>
<tr><td><i>Server:</i> No SubProgram was stopped because none was active.<br><i>"StopSubprogram"</i></td></tr>
<tr><td rowspan="2"><code>16#6C11</code></td><td colspan="1"><code>INFO_JOBID_NOT_RUNNING</code></td></tr>
<tr><td><i>Server:</i> A program for the supplied JobID is not running or does not exist.<br><i>"StopSubprogram"</i></td></tr>
<tr><td rowspan="2"><code>16#6C12</code></td><td colspan="1"><code>INFO_INSTANCEID_NOT_RUNNING</code></td></tr>
<tr><td><i>Server:</i> A program for the supplied InstanceID is not running or does not exist.<br><i>"StopSubprogram"</i></td></tr>
<tr><td rowspan="2"><code>16#6C13</code></td><td colspan="1"><code>INFO_WAITING_AT_BLEND_ZONE</code></td></tr>
<tr><td><i>Server:</i> The robot is waiting at the blending zone.<br><i>Motion commands</i></td></tr>
<tr><td rowspan="2"><code>16#6C14</code></td><td colspan="1"><code>INFO_JOG_INTERRUPTED_BY_GROUP_STOP</code></td></tr>
<tr><td><i>Server:</i> Jog motion was interrupted by GroupStop.<br><i>"GroupJog"</i></td></tr>
<tr><td rowspan="2"><code>16#6C15</code></td><td colspan="1"><code>INFO_JOG_INTERRUPTED_BY_RA_STATE</code></td></tr>
<tr><td><i>Server:</i> Jog motion was interrupted by RA sequence state INTERRUPTED.<br><i>"GroupJog"</i></td></tr>
<tr><td rowspan="2"><code>16#6C19</code></td><td colspan="1"><code>INFO_MANUAL_START_IGNORED_DURING_EMPTY_SEQ</code></td></tr>
<tr><td><i>Server:</i> Manual start is ignored when the sequence is empty.<br><i>"EnableRobot"</i></td></tr>
<tr><td rowspan="2"><code>16#6C70</code></td><td colspan="1"><code>INFO_SERVER_LOG_OLDEST_OVERWRITTEN</code></td></tr>
<tr><td>Server log oldest overwritten.</td></tr>
<tr><td rowspan="2"><code>16#6D51</code></td><td colspan="1"><code>INFO_PARAM_INDEX_ZERO_NOT_WRITEABLE</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value - A value was given for index 0. Index 0 is not writeable. Remove the value or change the index.<br><i>"WriteIntegers", "WriteReals", "WriteAnalogOutputs", "ReadDigitalInputs", "ReadDigitalOutputs", "ReadIntegers", "ReadReals"</i></td></tr>
<tr><td rowspan="2"><code>16#6D52</code></td><td colspan="1"><code>INFO_PARAM_OUTPUT_BITMASK_INVALID_FOR_NON_ZERO_INDEX</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value OutputBitmask - No bitmask was given for a non zero index. Set the index to zero, or set a valid bitmask.<br><i>"WriteDigitalOutputs"</i></td></tr>
<tr><td rowspan="2"><code>16#6D53</code></td><td colspan="1"><code>INFO_PARAM_OUTPUT_BITMASK_INVALID_FOR_ZERO_INDEX</code></td></tr>
<tr><td><i>Server:</i> Invalid parameter value OutputBitmask - A bitmask was given for a zero index. Set the bitmask to zero, or set a non zero index.<br><i>"WriteDigitalOutputs"</i></td></tr>
<tr><td rowspan="2"><code>16#6D54</code></td><td colspan="1"><code>INFO_TRIGGER_PARAMETERS_NOT_USED</code></td></tr>
<tr><td>Trigger parameters not used.</td></tr>
<tr><td rowspan="2"><code>16#6F01</code></td><td colspan="1"><code>INFO_CMD_INTERRUPTED_BY_RA_STATE</code></td></tr>
<tr><td><i>Server:</i> Command interrupted due to RA sequence state INTERRUPTED.<br><i>All sequence related commands</i></td></tr>
<tr><td rowspan="2"><code>16#6F02</code></td><td colspan="1"><code>INFO_CMD_INTERRUPTED_BY_RA_NOT_ENABLED</code></td></tr>
<tr><td><i>Server:</i> Command interrupted due to RA power state NOT_ENABLED.<br><i>All sequence related commands</i></td></tr>
<tr><td rowspan="2"><code>16#6F03</code></td><td colspan="1"><code>INFO_CMD_INTERRUPTED_BY_RA_SEQ_STATE_DURING_STEP_MODE</code></td></tr>
<tr><td><i>Server:</i> Command interrupted due to RA sequence state INTERRUPTED while single step mode is active.<br><i>All sequence related commands</i></td></tr>
<tr><td rowspan="2"><code>16#8FFF</code></td><td colspan="1"><code>INFO_INTERNAL_ERROR_DURING_CMD</code></td></tr>
<tr><td><i>Server:</i> An RC internal error occurred during execution of this command. Check the message log for additional information.</td></tr>
</table>
