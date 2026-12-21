# RobotTask and initialization

[MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) is the heart of the library. It owns the
connection to one robot: it writes and reads the telegrams, supervises the LifeSign, sends the
commands of all other blocks, distributes the responses and keeps tools, frames and loads in step
with the robot controller. Without a running RobotTask no other block works; they end with
`ERR_COMMANDS_NOT_ENABLED` (`16#8612`).

## What the RobotTask does in every cycle

The RobotTask is not a command. It is the "driver" of the interface and runs as long as `Enable`
is TRUE. In every call it works through the same list:

1. Read the telegram of the robot from `RobotInData`: interface state, LifeSign, status word,
   override, optional cyclic data, acknowledges and response fragments.
2. Check the connection: LifeSign of the robot, consistency of the frame (the LifeSign in the
   header and the footer must be equal), telegram sequence numbers.
3. Hand the responses to the blocks that are waiting for them (through `AxesGroup`).
4. Run its own state machine: start-up, synchronization of the data.
5. Take the new commands and parameter changes that the blocks of this cycle registered, cut them
   into fragments and write the next telegram to `RobotOutData`.
6. Copy the state of the robot into `UserData`, the messages into `MessageLog` and its own log into
   `SystemLog`.

Its outputs tell the program how far the connection is:

| Output | TRUE when ... |
|---|---|
| `Busy` | `Enable` is TRUE and the RobotTask runs (also after an error, until `Enable` is reset) |
| `Initialized` | the connection is set up and the robot data are read. Commands are possible |
| `Synchronized` | in addition, all data sets selected in `SynchronizationModes` are the same on both sides |
| `Error` | the connection could not be set up or was lost. `ErrorID` tells why |

`WarningID` and `InfoID` report hints that do not stop the RobotTask, for example a data set with
an invalid synchronization mode or a `LifeSignTimeOut` that was raised to the minimum.

## Rules for the PLC program

- Call `MC_RobotTaskFB` **in every cycle**, in the same task as all command blocks of this robot.
  Do not skip it while the robot is idle: without telegrams the LifeSign stops and the robot drops
  the connection.
- Call it **after** the command blocks, so that a command started in this cycle is written to the
  fieldbus in the same cycle. Called before them, every command waits one cycle longer.
- Call every block instance **once** per cycle, at one central place. The program logic only sets
  inputs and reads outputs.
- **One RobotTask and one `AxesGroup` per robot.** A second RobotTask on the same `AxesGroup` is
  refused with `ERR_AXESGROUP_INVALID` (`16#8007`); a second RobotTask on the same telegram buffers
  with `ERR_PERIPHERY_INVALID` (`16#8008`). The first RobotTask is not disturbed.
- Pass the same `AxesGroup` variable to the RobotTask and to every block of this robot.
- Connect `RobotInData` / `RobotOutData` to the I/O area of the robot on the fieldbus. Each must be
  at least 64 bytes (otherwise `ERR_INVALID_LIBRARY_PARA`) and at least as long as the telegram
  length in `ParCfg.Com`.
- Declare `ToolData`, `FrameData`, `LoadData` and `WorkAreas` with the lower bound 0 (the
  RobotTask warns otherwise) and large enough for the robot (library parameters `TOOL_MAX`,
  `FRAME_MAX`, `LOAD_MAX`, `WORK_AREAS_MAX`).
- Set `ParCfg.Plc.CycleTime` to the cycle time of the task; it is added to the timeouts of the
  LifeSign supervision.
- Pass the current date and time in `SystemTime`; it is used for the time stamps of the logs.
- `AxesGroupID` selects the robot arm when one controller serves several arms over one connection.
  For one robot leave it at 0. Valid are 0 … 15; other values end with `16#80AA`.

```iecst
// 1. all command blocks of this robot
MoveLin(AxesGroup := AxesGroup);
ReadPos(AxesGroup := AxesGroup);

// 2. the RobotTask, last
RobotTask(Enable            := RobotEnable,
          RobotName         := 'Robot1',
          SystemTime        := SysTime,
          RobotInData       := RobotIn,          // I/O area of the robot on the fieldbus
          RobotOutData      := RobotOut,
          UserData          := UserData,          // state of the robot, updated every cycle
          ToolData          := ToolData,
          FrameData         := FrameData,
          LoadData          := LoadData,
          WorkAreas         := WorkAreas,
          SWLimits          := SWLimits,
          DefaultDynamics   := DefaultDynamics,
          ReferenceDynamics := ReferenceDynamics,
          SystemLog         := SystemLog,
          MessageLog        := MessageLog,
          AxesGroup         := AxesGroup);
```

The declarations of these variables are shown in
[Getting started: TwinCAT](GettingStarted-TwinCAT#3-declare-the-robot).

In Python and C++ the `SrciClient` ([Python](GettingStarted-Python), [C++](GettingStarted-Cpp)) or a
`RobotProgram` does this for you: it
calls all added blocks and then the RobotTask in a fixed cycle (default 10 ms).

## Configuration: ParCfg

`ParCfg` is read **once, at the rising edge of `Enable`**. Changes take effect after the next
initialization (`Enable` FALSE → TRUE). The RobotTask reports some late changes: a changed
synchronization mode gives an info (`INFO_CHANGE_…_SYNC_MODE_…`), changed optional cyclic data the
warning `WARN_TELEGRAM_NO_CHANGED_DURING_OPERATION`. Other changes are ignored silently until the
next start.

### ParCfg.Com – the connection

| Member | Meaning | Default |
|---|---|---|
| `TelegramLengthPlcToRob` | length of the telegram PLC → robot [bytes]. 64 … size of `RobotOutData`; below 128 the RobotTask warns that little room is left for commands | 256 |
| `TelegramLengthRobToPlc` | length of the telegram robot → PLC [bytes], same limits with `RobotInData` | 256 |
| `LifeSignTimeOut` | the connection counts as lost when the LifeSign of the other side does not change for this time. Below 10 ms it is set to 10 ms (info) | `T#50MS` |
| `TwoSequences` | split the acyclic part into two telegram sequences (see below) | FALSE |

A wrong telegram length stops the start-up with `ERR_TELEGRAM_LENGTH_MISMATCH_0x80A3`. Both lengths
must match the configuration of the robot (the fieldbus module); the robot reports a mismatch as
`16#A3` in its interface state.

> [!TIP]
> Many robots need a longer `LifeSignTimeOut` than the default 50 ms, especially behind a PLC
> bridge or with a slow fieldbus cycle. Start with 300 … 500 ms (JAKA: at least 300 ms, 500 ms
> recommended) and make it shorter only when the connection is stable.

### ParCfg.Plc – the PLC side

| Member | Meaning | Default |
|---|---|---|
| `CycleTime` | cycle time of the PLC task | `T#10MS` |
| `Parameter.SynchronizationModes` | which data sets are kept in step, and in which direction – see [Synchronization of data](#synchronization-of-data) | all `NO_SYNCHRONIZATION` |
| `Parameter.SyncUserInteraction` | per data set: TRUE = differences found at the start-up are not copied automatically; the program decides (see below) | all FALSE |
| `Parameter.ManufacturedID`, `OrderID`, `SerialNumber`, `FirmwareVersion`, `InterfaceVersion` | identification of your PLC application; copied to `UserData` | empty |
| `OptionalCyclic` | optional cyclic data that the PLC sends in every cycle (data for a subprogram, a position) | all FALSE |

### ParCfg.Rob – what the robot is told

The values in `Rob.Parameter` are sent to the robot by
[MC_ExchangeConfigurationFB](FunctionBlocks-Additional-MC_ExchangeConfigurationFB) during the start-up.

| Member | Meaning | Default |
|---|---|---|
| `Parameter.MessageLevel` | lowest severity of the messages the robot sends to the `MessageLog` (`DEBUG`, `INFO`, `WARNING`, `ERROR`) | `WARNING` |
| `Parameter.DelayTime` | wait time [ms] before the first motion of an empty motion buffer starts – gives the PLC time to send the following motions for blending | 0 |
| `Parameter.WaitForNrOfCmd` | number of motions the robot collects before it starts, so that it can plan the blending | 0 |
| `Parameter.WaitAtBlendingZone` | FALSE: a single motion without successor goes to its end point; TRUE: it stops where the blending zone begins | FALSE |
| `Parameter.AllowDynamicBlending` | allows blending around a `CallSubprogram` in the sequence | FALSE |
| `Parameter.AllowSecSeqWhileSubprogram` | allows the switch to the secondary sequence while a subprogram runs in the sequence | FALSE |
| `Parameter.SyncReaction` | what the robot does while data are not in step (see below) | `NO_REACTION` |
| `Parameter.SyncDelay` | delay [ms] between detecting data out of step and the `SyncReaction` | 0 |
| `OptionalCyclic` | optional cyclic data that the robot sends in every cycle (positions, forces, currents, subprogram data) | all FALSE |

How the robot uses `DelayTime`, `WaitForNrOfCmd` and `WaitAtBlendingZone` depends on the robot;
see the vendor pages.

### Optional cyclic data and the telegram number

`Plc.OptionalCyclic` and `Rob.OptionalCyclic` are bit fields. Each TRUE adds a block of data to
every telegram – for example `Rob.OptionalCyclic.UseCartesianPosition`: the robot sends its TCP
position in every cycle, and you read it in `UserData.CartesianPosition` without any command. The
bits together form the *telegram number* of each direction; the RobotTask sends it in the header,
and the robot checks it at the start-up:

- The selected data must fit into the telegram length; otherwise the robot reports `16#A6`.
- A combination the robot does not support is reported as `16#AC`.
- The extended positions need the short ones. If you select `UseCartesianPositionExt` without
  `UseCartesianPosition` (or the joint variant), the RobotTask switches the short one on itself
  and reports an info.
- Every byte of cyclic data is missing for the commands. Select only what you use.

### Two telegram sequences

> [!NOTE]
> These *telegram sequences* belong to the transport of the telegram. They have nothing to do with
> the primary and secondary **motion** sequences on the page [Sequences](Concepts-Sequences).

The acyclic part of the telegram carries the command fragments (see
[Architecture](Concepts-Architecture#the-telegram)). Each fragment block has a sequence number, and
the receiver acknowledges it; the next block is sent after the acknowledge. With one telegram
sequence only one block is on its way at a time. With **two** telegram sequences the acyclic part is
split into two halves with their own numbers, and the two halves are sent in turn. A new half can
leave while the other one still waits for its acknowledge – this helps when the robot needs more
than one cycle to answer. Each half carries fewer bytes.

To use it, set all three, and the robot must support it:

```iecst
RobotTask.ParCfg.Com.TwoSequences                    := TRUE;
RobotTask.ParCfg.Plc.OptionalCyclic.UseTwoSequences  := TRUE;
RobotTask.ParCfg.Rob.OptionalCyclic.UseTwoSequences  := TRUE;
```

If they differ, the start-up stops with `ERR_TELEGRAM_NUMBER_INVALID_0x80AB`. `UserData.ActivateTwoSequences`
shows the active setting. If unsure, keep the default (one sequence).

## The start-up sequence

At the rising edge of `Enable` the RobotTask takes `ParCfg`, checks it, sets `Busy` and starts the
start-up. The handshake runs in the header of the telegram: the PLC writes a *control* value, the
robot answers with its *interface state* (`TelegramState`).

![cc_startup_handshake](images/figures/cc_startup_handshake.svg)

1. **Handshake** (step 1). The RobotTask reacts to the state the robot reports:

   | `TelegramState` of the robot | The RobotTask sends | Meaning |
   |---|---|---|
   | `READY_FOR_INITIALIZATION` | `INITIALIZE` | the robot waits for a new connection |
   | `READY_TO_RESUME` | `RESUME` | the robot still holds commands of the last connection and can go on |
   | `INITIALIZED` (before the RobotTask asked for it) | `RESET` | the robot is still connected from an earlier start, e.g. after a restart of the PLC only. After the reset the normal handshake follows |
   | `16#A1` … `16#AC` (interface error) | `RESET` | the error is acknowledged; the command register of the robot is cleared |
   | `16#AD` (connection lost on the robot side) | `RESET` | as above |

   When the robot reports `INITIALIZED`, the control value goes back to `NONE` and the **SRCI major
   versions** of the library and of the robot are compared. Different major versions stop the
   start-up with `ERR_SRCI_MAJOR_VERSION_INCOMPATIBLE_0x80A4`.
2. **Messages** (steps 2–3). [MC_ReadMessagesFB](FunctionBlocks-Read-MC_ReadMessagesFB) is enabled with `MessageLevel` and stays
   enabled; from now on all messages of the robot arrive in the `MessageLog` (see
   [Diagnostics](Concepts-Diagnostics#the-message-buffer)).
3. **Configuration** (steps 4–5). [MC_ExchangeConfigurationFB](FunctionBlocks-Additional-MC_ExchangeConfigurationFB) sends `ParCfg.Rob.Parameter`,
   the `LifeSignTimeOut` and the synchronization settings, and receives the size of the command
   register and the highest tool, frame, load and work area numbers of the robot. It stays enabled:
   the synchronization needs it.
4. **Robot data** (steps 6–7). [MC_ReadRobotDataFB](FunctionBlocks-Read-MC_ReadRobotDataFB) reads manufacturer, firmware, used axes
   and units and the list of supported functions into `AxesGroup.State.RobotData` (also in
   `UserData`, e.g. `UserData.RCSupportedFunctions`). Then **`Initialized` becomes TRUE**: from now
   on all other blocks can send commands.
5. **Synchronization.** Tools, frames, loads, work areas, SW limits and dynamics are compared with
   the robot and copied in the configured direction. When all selected data are in step,
   **`Synchronized` becomes TRUE**.

The three blocks of steps 2–4 are internal instances of the RobotTask; you do not call them
yourself. When the robot answers at once, the start-up up to `Initialized` takes some 15 cycles;
the synchronization of 20 tools takes a few seconds, because every entry is read with its own
command.

> [!IMPORTANT]
> `Synchronized` becomes TRUE only if **at least one** data set is selected in
> `SynchronizationModes`. With all modes at `NO_SYNCHRONIZATION` (the default) it stays FALSE –
> wait for `Initialized` in that case.

### What can go wrong at the start-up

Each step has a time limit of 5 s. If it expires, `Error` becomes TRUE; `ErrorAddTxt` names the
step (`_stepCmd = n`, the numbers above). The RobotTask stays in the step – reset `Enable` to start
again.

| `ErrorID` | Cause | What to do |
|---|---|---|
| `ERR_TIMEOUT_CMD` (`_stepCmd = 1`) | the robot does not answer the handshake: no data exchange, wrong I/O mapping, robot interpreter not started | check the fieldbus connection and the robot program (vendor pages) |
| `16#A1` … `16#AC` (after the timeout) | the robot reported this interface error during the handshake, e.g. `16#A3` wrong telegram length, `16#A6` cyclic data too large | see [Error IDs](Reference-ErrorIDs) |
| `ERR_TELEGRAM_LENGTH_MISMATCH_0x80A3` | telegram length below 64 bytes or larger than `RobotInData` / `RobotOutData` | fix `ParCfg.Com` or the arrays |
| `ERR_TELEGRAM_NUMBER_INVALID_0x80AB` | `TwoSequences` not set in all three places | see [Two telegram sequences](#two-telegram-sequences) |
| `ERR_SRCI_MAJOR_VERSION_INCOMPATIBLE_0x80A4` | library and robot use different SRCI major versions | use matching versions |
| `ERR_TIMEOUT_CMD` (`_stepCmd = 3`, `5` or `7`) or the error of the internal block | the robot refuses or does not answer ReadMessages, ExchangeConfiguration or ReadRobotData | look at the `MessageLog` and the `SystemLog` |
| `ERR_SYNC_…_COUNT_RC_HIGHER_THAN_PLC` | the robot has more tools, frames, loads or work areas than the PLC array | enlarge the array / the library parameter |

## Synchronization of data

Tools, frames, loads, work areas, software limits and dynamics exist twice: in the variables of the
PLC (`ToolData`, `FrameData`, … at the RobotTask) and in the robot controller.
`Plc.Parameter.SynchronizationModes` defines per data set and per phase which side wins:

| Value | Meaning |
|---|---|
| `NO_SYNCHRONIZATION` | not compared |
| `CLIENT_TO_SERVER` | the PLC values are written to the robot |
| `SERVER_TO_CLIENT` | the robot values are read into the PLC |
| `AUTOMATIC` | after the start-up only: the side that changed an entry wins |

Index `[SyncTime.DURING_START_UP]` applies while connecting, `[SyncTime.AFTER_START_UP]` while
running. `AUTOMATIC` during the start-up, or an undefined mode, is not used: the RobotTask reports a
warning for this data set (`WARN_TOOL_DATA_SYNC_MODE_INVALID`, …) and does not compare it; it does
not stop with an error.

![synchronization](images/figures/synchronization.svg)

### Which data are synchronized

| Data set | PLC side (in-out of the RobotTask) | Mode in `SynchronizationModes` | Flag in `UserData` |
|---|---|---|---|
| tools | `ToolData[0..TOOL_MAX-1]` | `.Tool[...]` | `ToolDataSynchronizing` |
| frames | `FrameData[0..FRAME_MAX-1]` | `.Frame[...]` | `FrameDataSynchronizing` |
| loads | `LoadData[0..LOAD_MAX-1]` | `.Load[...]` | `LoadDataSynchronizing` |
| work areas | `WorkAreas[...]` | `.WorkAreas[...]` | `WorkAreaDataSynchronizing` |
| software limits | `SWLimits` | `.SWLimits[...]` | `SWLimitsSynchronizing` |
| default dynamics | `DefaultDynamics` | `.DefaultDynamics[...]` | `DefaultDynamicsSynchronizing` |
| reference dynamics | `ReferenceDynamics` | `.ReferenceDynamics[...]` | `ReferenceDynamicsSynchronizing` |

### How it works

- **At the start-up** the RobotTask reads every entry of the robot (tools, frames and loads from
  number 1; number 0 is fixed on the robot and never written) and compares it with the PLC copy.
  Then it copies the differing entries in the direction of `[DURING_START_UP]`. Equal entries are
  not touched.
- **After the start-up** the RobotTask watches both sides. A change in the PLC array is noticed by
  comparison with the last value in step; a change on the robot is reported by the robot through
  the change counters of ExchangeConfiguration. Which way the entry is copied depends on
  `[AFTER_START_UP]`: `CLIENT_TO_SERVER` always restores the PLC value on the robot,
  `SERVER_TO_CLIENT` always takes the robot value, `AUTOMATIC` copies from the side that changed.
- A data set that the robot cannot read **and** write (see `RCSupportedFunctions`) counts as in
  step and is not compared.
- `Synchronized` is TRUE when no selected data set is out of step.
- The `…Synchronizing` flags in `UserData` show that the RobotTask writes the PLC entries of this
  data set to the robot at the start-up; they are reset when this write is done (up to library
  1.5.5.0 they stayed TRUE). Use `Synchronized` to know that the data are in step.

### Choosing the modes

| Your situation | During start-up | After start-up |
|---|---|---|
| The PLC program is the master of the data (recipes, tool data from a database) | `CLIENT_TO_SERVER` | `CLIENT_TO_SERVER` |
| The data are taught at the robot; the PLC only uses them | `SERVER_TO_CLIENT` | `SERVER_TO_CLIENT` |
| Data are changed on both sides during operation | `SERVER_TO_CLIENT` or `CLIENT_TO_SERVER` | `AUTOMATIC` |
| A data set is not used at all | `NO_SYNCHRONIZATION` | `NO_SYNCHRONIZATION` |

```iecst
// tools taught at the robot: read them at the start-up, follow changes on both sides later
RobotTask.ParCfg.Plc.Parameter.SynchronizationModes.Tool[SyncTime.DURING_START_UP] := SyncMode.SERVER_TO_CLIENT;
RobotTask.ParCfg.Plc.Parameter.SynchronizationModes.Tool[SyncTime.AFTER_START_UP]  := SyncMode.AUTOMATIC;
```

- Writing with [MC_WriteToolDataFB](FunctionBlocks-Write-MC_WriteToolDataFB), [MC_WriteFrameDataFB](FunctionBlocks-Write-MC_WriteFrameDataFB), [MC_WriteLoadDataFB](FunctionBlocks-Write-MC_WriteLoadDataFB)
  changes the robot and the PLC copy at the same time; the data stay in step.
- If the robot refuses a value (e.g. a load above the payload), the PLC copy is **not** changed and
  the message of the write command tells why.
- With `CLIENT_TO_SERVER` at the start-up **every differing entry** of the PLC array is written,
  also the ones you never filled. An empty entry can be refused by the robot (for example a tool
  with `LoadNo` 0). The RobotTask then reports `WARN_TOOL_SYNC_FAILED_BY_ERROR_OF_READ_OR_WRITE_CMD`,
  and after the step time of 5 s `ERR_TIMEOUT_CMD`; `Initialized` falls. Fill all entries with
  valid data, or read them from the robot first.
- The data sets `DefaultDynamics` and `ReferenceDynamics` of the RobotTask are the PLC copy of the
  robot's values and start with 0.0. Do not write them to the robot with `CLIENT_TO_SERVER` before
  you filled them.
- With `SyncUserInteraction.<data set>` = TRUE the RobotTask does not copy differences found at the
  start-up. It reports a warning (`WARN_TOOL_NUMBER_SYNC_ERROR`, …), and the program resolves the
  difference itself with the read and write blocks. After 5 s the RobotTask reads the robot data
  again and compares once more.

`Rob.Parameter.SyncReaction` tells the robot what to do while the data are not in step:

| `SyncReaction` | Robot behaviour while not in step |
|---|---|
| `NO_REACTION` | none |
| `NO_AUTOMATIC_DISABLE` | the robot can only be enabled when in step |
| `INTERRUPT_WHEN_SEQUENCE_IS_EMPTY` | as above, and the sequence is interrupted when no motion is buffered; continuing needs the data in step |
| `IMMEDIATE_INTERRUPT` | as above, but the sequence is interrupted at once |

The robot refuses blocked commands with `ERR_RI_NOT_SYNCHRONIZED` (`16#8C06`, enable) or
`ERR_RI_NOT_SYNCHRONIZED_CONTINUE_DENIED` (`16#8C30`, continue). `SyncDelay` gives the RobotTask
time to copy an entry before the robot reacts.

## The LifeSign

Both sides put a counter into every telegram. The PLC counts 1 … 15 and starts at 1 again (0 only
in the very first telegram); the robot does the same with its own counter. Each side watches the
counter of the other:

- The RobotTask expects a new value of the robot's LifeSign within `LifeSignTimeOut` +
  `CycleTime`.
- The robot expects a new value of the PLC LifeSign within the `LifeSignTimeOut` that
  ExchangeConfiguration sent to it.
- The RobotTask also expects that at least one telegram sequence is acknowledged within
  4 × `LifeSignTimeOut`.

![cc_lifesign_loss](images/figures/cc_lifesign_loss.svg)

The LifeSign therefore depends on **every** link of the chain: the PLC task, the fieldbus, a bridge
or network in between, and the robot interpreter. A task that is stopped at a breakpoint, a task
overrun or a busy network can end the connection.

## When the connection is lost

When one of the checks fails, the RobotTask resets `Initialized` and `Synchronized` and reports
`Error` with the reason:

| `ErrorID` | Found by | Meaning |
|---|---|---|
| `16#80A5` `ERR_LIFESIGN_TIMEOUT_0x80A5` | RobotTask | the robot's LifeSign did not change in time |
| `16#80A8` `ERR_TELEGRAM_SEQ_TIMEOUT_0x80A8_0x80A8` | RobotTask | no telegram sequence was acknowledged for 4 × `LifeSignTimeOut` |
| `16#80A7` `ERR_INTERFACE_WAS_RESET_AFTER_INIT_0x80A7` | RobotTask | the robot left the state `INITIALIZED` and is ready for a new connection – it was reset or restarted |
| `16#A1` … `16#AD` | robot | the robot reports an interface error in its `TelegramState`, e.g. `16#A5`: it missed the LifeSign of the PLC |
| `16#80A2` `ERR_INIT_LOST_UNKNOWN_0x80A2` | RobotTask | the robot left `INITIALIZED` for an unknown reason |

What happens then:

- The robot stops on its side; how (brake, drives off) depends on the robot.
- Blocks whose `Execute` or `Enable` is still TRUE end with `Error` and `ERR_COMMANDS_NOT_ENABLED`.
  Commands that were on their way are lost.
- The RobotTask does **not** reconnect by itself. To connect again, reset `Enable` and set it
  again. The falling edge clears the error and the internal state; the rising edge starts the
  start-up as described above, including the synchronization.
- While `Enable` is FALSE the PLC LifeSign stands still, so the robot drops the connection as well.

```iecst
// reconnect after a lost connection, with a pause for the robot (e.g. after its restart)
CASE Connect OF
  0:  RobotEnable := TRUE;
      IF RobotTask.Error AND NOT RobotTask.Initialized THEN
        LastRobotError := RobotTask.ErrorID;     // keep the reason for the HMI
        RobotEnable    := FALSE;                 // falling edge: the RobotTask resets itself
        Connect        := 10;
      END_IF

  10: ReconnectDelay(IN := TRUE, PT := T#3S);
      IF ReconnectDelay.Q THEN
        ReconnectDelay(IN := FALSE);
        Connect := 0;                            // next cycle: rising edge of Enable
      END_IF
END_CASE
```

Do not reconnect blindly in a loop: a configuration error (wrong length, wrong version) does not go
away by trying again. Show `ErrorID` on the HMI and limit the number of attempts. After a
reconnection the robot is usually not enabled; enable it again with [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB).

## Restart

- **Restart of the PLC** (or a new download) while the robot keeps running: at the next start the
  robot is often still `INITIALIZED` from the old connection. The RobotTask notices this and sends
  `RESET` first, then the normal handshake follows. Commands of the old connection are discarded.
- **Restart of the robot controller**: some changes (e.g. with [MC_WriteSystemVariableFB](FunctionBlocks-Write-MC_WriteSystemVariableFB) or
  [MC_WriteRobotSWLimitsFB](FunctionBlocks-Write-MC_WriteRobotSWLimitsFB)) take effect only after a restart; the robot shows this with
  `UserData.RestartRequested`, and `UserData.RestartInProgress` is TRUE while it restarts.
  [MC_RestartControllerFB](FunctionBlocks-General-MC_RestartControllerFB) starts it. The connection is lost during the restart; reconnect as
  shown above when the robot is back.
- **New configuration**: changes of `ParCfg` need a restart of the RobotTask (`Enable` FALSE →
  TRUE). A running program is aborted by this – change the configuration only while the robot is
  idle.

## Several robots

Each robot gets its own set: one `MC_RobotTaskFB`, one `AxesGroup`, its own I/O areas, data arrays
and logs, and its own command blocks. The sets do not share anything. Run them in the same task or
in different tasks – but all blocks of one robot belong to the task of its RobotTask.

## Python

```python
from srci.api import SrciClient
from srci.transport import TcpTransport
from srci.types import MessageLevel, SyncMode, SyncTime

client = SrciClient(TcpTransport("192.168.2.10", 5000, 256, 256))
cfg = client.program.ParCfg                     # before the first wait: configure
cfg.Com.LifeSignTimeOut = 500                   # [ms]
modes = cfg.Plc.Parameter.SynchronizationModes
modes.Tool[SyncTime.DURING_START_UP] = SyncMode.SERVER_TO_CLIENT
modes.Tool[SyncTime.AFTER_START_UP] = SyncMode.AUTOMATIC
cfg.Rob.Parameter.MessageLevel = MessageLevel.WARNING

client.wait_initialized(timeout=15.0)           # starts the cycle, waits for Initialized
task = client.program.robot_task                # the MC_RobotTaskFB instance
client.run_until(lambda: task.Synchronized, timeout=15.0)
print(client.program.user_data.RCManufacturer)

# reconnect after an error: Enable FALSE for some cycles, then TRUE again
if task.Error:
    client.program.enable = False
    client.run(5)
    client.program.enable = True
    client.wait_initialized(timeout=15.0)
```

`client.program` is the `RobotProgram`: `ParCfg`, `robot_task`, `axes_group`, `user_data`, the
data lists `tools`, `frames`, `loads`, … and the `enable` flag are its attributes.

## C++

```cpp
TcpTransport transport("192.168.2.10", 5000, 256, 256);
SrciClient client(transport);
RobotProgram& program = client.program();
program.ParCfg.Com.LifeSignTimeOut = 500;       // [ms], before the first wait: configure
auto& modes = program.ParCfg.Plc.Parameter.SynchronizationModes;
modes.Tool[SyncTime::DURING_START_UP] = SyncMode::SERVER_TO_CLIENT;
modes.Tool[SyncTime::AFTER_START_UP] = SyncMode::AUTOMATIC;
program.ParCfg.Rob.Parameter.MessageLevel = MessageLevel::WARNING;

client.wait_initialized(15.0);                  // starts the cycle, waits for Initialized
MC_RobotTaskFB& task = program.robot_task;      // the MC_RobotTaskFB instance
client.run_until([&] { return task.Synchronized; }, 15.0);
client.call([&] { std::printf("%s\n", program.user_data.RCManufacturer.c_str()); });

// reconnect after an error: Enable FALSE for some cycles, then TRUE again
bool error = false;
client.call([&] { error = task.Error; });
if (error) {
    client.call([&] { task.Enable = false; });
    client.run(5);
    client.call([&] { task.Enable = true; });
    client.wait_initialized(15.0);
}
```

`client.program()` is the `RobotProgram` with the same members as in Python; `Enable` is the input
of `robot_task` itself. All members are listed in the [C++ API](Cpp-API#robotprogram).

## Typical mistakes

| Symptom | Cause |
|---|---|
| `Initialized` never TRUE, `ERR_TIMEOUT_CMD` with `_stepCmd = 1` | no telegrams arrive: I/O mapping, fieldbus, robot interpreter not running |
| `Synchronized` never TRUE, no error | no data set selected in `SynchronizationModes` – nothing to synchronize |
| connection drops every few minutes (`16#80A5`, `16#A5`) | `LifeSignTimeOut` too short for the slowest cycle of the chain |
| every command waits one cycle longer than expected | the RobotTask is called before the command blocks |
| commands of a second program part never start | blocks of one robot called in another task, or a second `AxesGroup` |
| tool values in the PLC are overwritten at every start | `SERVER_TO_CLIENT` at the start-up – intended if the robot is the master |
| a changed `ParCfg` has no effect | it is read only at the rising edge of `Enable` |
