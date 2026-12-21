# Troubleshooting

Start from what you see. Each section names the usual causes in the order in which they are found
in practice, and what to check. The meaning of every code and a short remedy are in
[Error IDs](Reference-ErrorIDs); how messages are collected is explained in
[Diagnostics](Concepts-Diagnostics).

> [!TIP]
> Before you search: look at `AxesGroup.MessageLog` (newest message first). The robot usually
> tells there in plain text why it refused something – more precisely than the code on the block.

## The RobotTask does not become `Initialized`

The RobotTask stays `Busy`, or ends with `Error`, and no command can be sent
(`ERR_COMMANDS_NOT_ENABLED` on every block).

1. **No telegrams at all.** The fieldbus is not running or the I/O variables are not linked.
   Check the state of the fieldbus device and that `TelegramState` of the robot changes when you
   enable the RobotTask. On a TCP bridge: is the bridge connected (see its status)?
2. **Telegram length** (`16#80A3`). Input and output length of the RobotTask must match the modules
   of the robot exactly – in both directions.
3. **Robot not in an external mode.** Many robots accept commands only when the control source is
   set to *external* (often only possible in automatic mode). Look at the teach pendant.
4. **Version** (`16#80A4`). The robot speaks another SRCI major version.
5. **LifeSign** (`16#80A5` right after the start). The PLC task is too slow for the `LifeSignTimeOut`,
   or the robot needs more time. Try 300 … 500 ms.
6. **The robot was still connected** from an earlier session (PLC restarted, robot not). The
   RobotTask resets the interface itself; if it still hangs, reset `Enable` of the RobotTask, wait a
   second and set it again.

## `Initialized`, but not `Synchronized`

The commands work, but `Synchronized` stays FALSE and EnableRobot may be refused
(`ERR_RI_NOT_SYNCHRONIZED`).

- **Arrays too small** (`ERR_SYNC_…_COUNT_RC_HIGHER_THAN_PLC`, `WARN_…_ARRAY_TOO_SHORT`): the robot
  has more tools, frames or loads than the PLC arrays hold. Increase `TOOL_MAX`, `FRAME_MAX`,
  `LOAD_MAX`.
- **Direction not clear** (`WARN_…_SYNC_ERROR`, `…_BOTH_SIDES_CHANGED`): the data differ and the
  synchronization mode does not say which side wins. Set `CLIENT_TO_SERVER` or `SERVER_TO_CLIENT`.
- **Writing refused**: the robot refused a value of the PLC data (the message of the write command
  names it). Correct the data in the PLC.

See [Synchronization of data](Concepts-RobotTask#synchronization-of-data).

## The robot does not switch on

[MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB) does not become `Enabled`.

| What you see | Cause | What to do |
|---|---|---|
| `ERR_ROBOT_DISABLED_BY_ERROR` (`16#8C04`) | an error is pending on the robot | [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB) first, then Enable again |
| `ERR_ENABLE_SWITCH_REQUIRED` | T1/T2: enabling switch not pressed | press it, then Enable |
| `ERR_CMD_ONLY_ONE_INSTANCE_ALLOWED` right after a disable | the robot is still switching off | wait a moment (about 1 … 2 s on some robots) before the next Enable |
| `ERR_RI_NOT_SYNCHRONIZED` | `SyncReaction` forbids enabling while not synchronized | see the section above |
| nothing happens, `Busy` stays | the robot waits for something at the pendant (mode, acknowledgement) | look at the teach pendant |

## A motion does not start

The block is `Busy`, maybe `CommandBuffered`, but the robot does not move.

1. **Drives off.** The motion waits with `CommandInterrupted` (info `INFO_CMD_INTERRUPTED_BY_RA_NOT_ENABLED`).
   Enable the robot.
2. **Commands before it are still running** – it waits in the buffer. That is normal; see
   [Function block behavior](Concepts-FunctionBlockBehavior#several-motions-in-a-row-the-buffer).
3. **Manual mode with HoldToRun.** In T1/T2 External every buffered command waits for a rising
   edge of `HoldToRun` of EnableRobot. Some robots show the waiting command as `CommandInterrupted`
   instead of `CommandBuffered`.
4. **Override 0 %.** The motion is `Active`, but the speed is 0. Check [MC_ChangeSpeedOverrideFB](FunctionBlocks-BasicMove-MC_ChangeSpeedOverrideFB).
5. **The robot is interrupted** (GroupInterrupt, or a jog in the secondary sequence). Continue
   with [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB) – after [MC_ReturnToPrimaryFB](FunctionBlocks-BasicMove-MC_ReturnToPrimaryFB) if the robot was moved away.

## A motion is refused

The block ends with `Error` right away.

- **`16#84xx`, `16#86xx`, `ERR_INVALID_PAR_CMD`** – the library found the problem before sending.
  `ErrorAddTxt` names the parameter.
- **`16#8Dxx`** – the robot refused a value. Typical: a dynamics rate the robot does not like (set
  rates explicitly instead of leaving 0), a tool or frame that does not exist.
- **`ERR_TOOLNO_UNAVAILABLE` / `ERR_FRAMENO_UNAVAILABLE`** (`16#8413` / `16#8415`) – the tool or
  frame number does not exist on the robot (it reports its highest numbers at the start-up).
- **`ERR_PROCSEQFLAG_CHANGED`** (`16#8609`) – `ProcessingMode` or `SequenceFlag` was changed while
  the block was busy; the robot still executes the command it received. See
  [Sequences](Concepts-Sequences#changing-processingmode-while-a-command-runs).
- **`16#8Exx`** – the robot does not support an optional value: `BlendingMode`, `OriMode`,
  `TurnMode`, `ConfigMode`, `DecelerationRate` / `JerkRate`. Leave such parameters at their
  default or use what the vendor page of your robot names.
- **`ERR_POSITION_NOT_REACHABLE` / `INFO_TARGET_POS_UNREACHABLE`** – outside the workspace, beyond a
  software limit, or not reachable with the requested configuration. Check target, tool, frame
  and `ConfigMode`.

## A motion stops or ends without `Done`

| What you see | Cause | What to do |
|---|---|---|
| `CommandAborted` | GroupStop, or another motion with `AbortingMode = ABORT` | intended? Otherwise check who sent it |
| `CommandInterrupted`, robot stands | GroupInterrupt, drives switched off, enabling switch released, HoldToRun released | remove the cause; GroupReset → Enable → GroupContinue |
| `Error` with `INFO_COLLISION_DETECTED` / `INFO_MOTION_ERROR` | collision or drive error | check the robot, then GroupReset |
| `Done` for one cycle only | `Execute` was already FALSE | evaluate `Done` every cycle, or keep `Execute` TRUE |
| new target ignored | a second rising edge on a busy motion block is ignored | wait for the end, or use a second instance |

## Jog, return and continue

- **Jog refused during a motion** (`ERR_JOG_NOT_ALLOWED_DURING_MOVE`): interrupt first.
- **Continue refused** (`ERROR_CONTINUE_NOT_POSSIBLE_BY_NOT_IN_PRIMARY_POS`): the robot is off its
  path. Run ReturnToPrimary first. In a manual mode some robots refuse to continue at all
  (`ERR_CONTINUE_NOT_POSSIBLE_BY_MANUAL_MODE`).
- **ReturnToPrimary refused**: the robot is farther away than `DistanceLimit`
  (`ERR_LIMIT_EXCEEDED_RETURN_POS`), or tool, frame or load data were changed meanwhile
  (`ERR_TOOLDATA_DIFFERS` …), or `ToolNo` / `FrameNo` differ from the interrupted motion.
- **ReturnToPrimary stays `Busy`**: on some robots it works only after the robot switched to the
  secondary sequence by a jog; see [Sequences](Concepts-Sequences).

## Writing data is refused

- **Tool, frame, load during a motion** (`ERR_WRITE_…_DURING_MOVE`): some robots write data only
  while standing still.
- **Load values** (`ERR_INVALID_PARAM_MASS_EXCEEDS_PAYLOAD`, `…_LOAD_…_OUT_OF_RANGE`,
  `ERR_OPTIONAL_PARAM_R…_NOT_SUPPORTED`): mass above the payload, or the robot does not take the
  inertia / orientation values – leave them 0.
- **Software limits** (`ERR_SWLIMITS_NOT_ALLOWED_ROBOT_IS_OUTSIDE`, `…_DURING_MOVE`): the robot
  must stand still and inside the new limits.
- **Digital outputs** (`INFO_PARAM_OUTPUT_BITMASK_INVALID_FOR_NON_ZERO_INDEX`): every index needs a
  bitmask that says which bits to change.

## Triggers do not fire

- `ListenerID` of the action must be the `EmitterID` of the trigger, and the action needs a
  trigger based `ProcessingMode` (trigger once / multiple).
- `WARN_TRIGGER_EVENT_WITHOUT_ASSOCIATED_ACTION`: the trigger fired, but nothing listens.
- Distance triggers in mm do not work for every motion (`WARN_TRIGGER_MODE2_NOT_SUPPORTED_FOR_ALL_MOVES`).

See [Triggers](Concepts-Triggers).

## The connection breaks during operation

`ERR_LIFESIGN_TIMEOUT_0x80A5` (`16#80A5`), `16#80A8` (telegram sequence timeout), `16#80A7`
(interface reset by the robot), `ERR_CONNECTION_LOST` (`16#8AAD`, the robot reports the lost
connection), `16#80A2` or a robot code `16#A1` … `16#AD`: the RobotTask resets `Initialized`.
Every block that still waits for an answer ends at once with `ERR_AXESGROUP_CLEARED` (`16#8617`) –
this error is a consequence; look at the RobotTask for the cause.

`ERR_FATAL_ERROR_REINIT_REQUIRED` (`16#9001`) is different: the interface itself is in an invalid
state, for example because the program sent more than 15 `GroupStop` / `GroupInterrupt` in one
cycle. The RobotTask reports the error to the robot and stays stopped until `Enable` is reset and
set again. Check the program for a stop block that is started in every cycle.

- **Cycle time.** A PLC task that sometimes takes much longer (online change, a heavy task with
  higher priority) misses LifeSigns. Check the task load; increase `LifeSignTimeOut`.
- **The robot pauses its LifeSign** after some errors for a few hundred ms. A timeout of 500 ms
  covers that on the robots tested so far.
- **Fieldbus.** Check the diagnostics of the fieldbus device.

After the cause is removed: reset `Enable` of the RobotTask, set it again, then GroupReset and
EnableRobot.

## Collect information for a report

When you ask the vendor of the robot or open an issue, these help most:

1. the message log (`AxesGroup.MessageLog`, all entries with time stamp),
2. a server log of the robot: [MC_CreateServerLogFB](FunctionBlocks-General-MC_CreateServerLogFB) right after the problem, then
   [MC_ReadServerLogFB](FunctionBlocks-General-MC_ReadServerLogFB),
3. `RobotData` of the axes group (manufacturer, firmware, interpreter version) and the library
   version,
4. the block, its parameters and the codes it reported,
5. with Python or C++: a log with level DEBUG (see [Python](Concepts-Diagnostics#logging-in-python),
   [C++](Concepts-Diagnostics#logging-in-c)).
