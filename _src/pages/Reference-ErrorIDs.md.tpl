# Error IDs

Every block reports a problem with `Error` = TRUE and a code in `ErrorID`; `ErrorIdEnum` carries the
same code as a value of {{type RobotLibraryErrorIdEnum}}, so a program or a watch window shows the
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
| `16#8C04` | `ERR_ROBOT_DISABLED_BY_ERROR` | An error is pending on the robot. Acknowledge it with {{fb MC_GroupResetFB}}, then enable again. |
| `16#8C31` | `ERR_ENABLE_SWITCH_REQUIRED` | In T1/T2 the enabling switch must be pressed to switch the drives on. |
| `16#8C02` | `ERROR_CONTINUE_NOT_POSSIBLE_BY_NOT_IN_PRIMARY_POS` | The robot was moved away from its path (e.g. by jogging). Run {{fb MC_ReturnToPrimaryFB}} before {{fb MC_GroupContinueFB}}. |
| `16#8E05` | `ERR_OPTIONAL_PARAM_BLENDING_MODE_NOT_SUPPORTED` | The robot does not support this blending mode. Choose another mode; the [robot vendor page](Introduction-RobotVendors) lists known limitations. |
| `16#8E09`, `16#8E10` | `ERR_OPTIONAL_PARAM_CONFIG_MODE_NOT_SUPPORTED`, `…TURN_MODE_NOT_SUPPORTED` | The robot does not support this `ConfigMode` / `TurnMode`. Set both explicitly; many robots accept only `FREE` or `SAME`. |
| `16#8D06` | `ERR_INVALID_PARAM_DECELERATION_RATE` | A rate is outside the range the robot accepts. Set the dynamics explicitly instead of leaving 0. |
| `5` | `ERR_FUNCTION_NOT_SUPPORTED` | The robot does not offer this function (`RCSupportedFunctions`). Check the [profile](Concepts-Profiles) of your robot. |
| `8` | `ERR_INVALID_PAR_CMD` | A parameter of `ParCmd` is out of range. The log of the library (log level *Error*) names the parameter. |

## Errors of the library

<a id="library"></a>

Found by the library itself: program faults, the parameter checks before a command is sent, and the
synchronization of tools, frames, loads and work areas between PLC and robot.

{{errors error low}}

## Communication and initialization

<a id="communication"></a>

Problems of the cyclic telegram exchange: connection, telegram length, LifeSign, telegram sequence
and version. They are reported by the RobotTask and stop all commands. When the cause is removed,
connect again with a new rising edge of `Enable` of the RobotTask (see [RobotTask and
initialization](Concepts-RobotTask#when-the-connection-is-lost)). Codes `16#A1` … `16#AC` in the table above have the same
meaning as `16#80A1` … `16#80AC`; `16#AD` (connection lost) is reported as `16#8AAD`.

{{errors error 80 8A 90}}

## Parameter checks of the library

<a id="parameters"></a>

The library checks the parameters of a command before it sends it. The robot never sees such a
command; correct the parameter named in the message and start the block again.

{{errors error 84}}

## Processing mode, sequences and triggers

<a id="processing"></a>

The combination of `ProcessingMode`, `SequenceFlag`, `EmitterID` and `ListenerID` does not fit, or
the block was used while the interface was not ready. See [Function block
behavior](Concepts-FunctionBlockBehavior), [Sequences](Concepts-Sequences) and
[Triggers](Concepts-Triggers).

{{errors error 86}}

## State of the robot

<a id="state"></a>

The robot controller refused the command because of its current state: drives off, an error
pending, the wrong operation mode, the robot off its path, a position it cannot reach. Bring the
robot into the required state and repeat the command.

{{errors error 8C}}

## Invalid parameter values (robot)

<a id="invalid-values"></a>

The robot controller checked a value and found it outside its range. The ranges depend on the
robot; its documentation tells the allowed values.

{{errors error 8D}}

## Optional values not supported

<a id="optional"></a>

The value is valid in SRCI, but optional, and this robot does not support it. Use a value that the
robot supports – typically the default of the parameter.

{{errors error 8E}}

## Command not possible

<a id="command"></a>

The command as a whole cannot be executed now: not implemented by the robot, a second instance not
allowed, the wrong sequence, local operation mode.

{{errors error 8F}}

## Internal errors of the robot interpreter

<a id="internal"></a>

The robot interpreter could not decode or manage a command. These point to a problem in the
interface (telegram content, command register) rather than in your program; note the code and the
message log and contact the robot vendor if it repeats.

{{errors error 9A}}

## Warnings

<a id="warnings"></a>

The command was executed, but something needs attention.

{{errors warning 70 73 76 7A 7C}}

## Information

<a id="infos"></a>

Events reported for information, e.g. a change of the operation mode or a command that was
interrupted by the state of the robot.

{{errors info low 60 66 6A 6C 6D 6F 8F}}
