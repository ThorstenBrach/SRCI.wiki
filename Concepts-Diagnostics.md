# Diagnostics

When something does not work, the library tells you in several places: at the block that failed,
at the RobotTask, in the message buffer of the axes group, in the system log of the library and,
on the robot, in the server log. This page shows where to look, how to read what you find, and a
procedure that leads to the cause in most cases.

## Where errors show up

| Place | What you find there | Lifetime |
|---|---|---|
| Outputs of the block (`Error`, `ErrorID`, ...) | the result of **this** command | while `Execute` / `Enable` is TRUE, at least one cycle after |
| Outputs of [MC_RobotTaskFB](FunctionBlocks-General-MC_RobotTaskFB) | problems of the connection and of the start-up | until the cause is gone and `Enable` is set again |
| `AxesGroup.MessageLog.Messages` | messages of the robot and of all blocks, with time stamp | until [GroupReset](FunctionBlocks-General-MC_GroupResetFB) or until pushed out |
| `AxesGroup.MessageLog.SystemLogs` | text log of the library: what it sent, received and decided | the last 32 lines |
| [UserData](Concepts-UserData) / status word | `ErrorPending`, `Enabled`, `OperationMode`, ... - the state of the robot now | always current |
| Server log on the robot | the robot's own detailed record | on the robot; read with [MC_ReadServerLogFB](FunctionBlocks-General-MC_ReadServerLogFB) |
| Python `logging` | the system log and the messages, if you connect them | as configured |
| C++ `IMessageLogger` | the system log, if you connect your own logger | as you program it |

The block outputs tell you **that** something failed. The message buffer often tells you **why**:
a motion that ends with a generic error of the robot is usually accompanied by a message of the
robot arm (RA) that names the real cause, for example a limit or a drive fault.

## Outputs of every block

| Output | Meaning |
|---|---|
| `Error` / `ErrorID` | the command failed; `ErrorID` is the code (`16#8xxx` for errors of the specification) |
| `ErrorIdEnum` | the same code as an enumeration value with a readable name ([RobotLibraryErrorIdEnum](Enumerations-RobotLibraryErrorIdEnum)); in TwinCAT the tooltip shows its description |
| `ErrorAddTxt` | additional text of the library (at most 40 characters), e.g. the block and its `Name` |
| `WarningID` / `WarningIdEnum` | the command worked, but something is not as expected (`16#7xxx`) |
| `InfoID` / `InfoIdEnum` | information (`16#6xxx`), e.g. why a motion was aborted |

`Error` and the IDs stay while `Execute` (or `Enable`) is TRUE and for at least one cycle after it
falls; the next start clears them. If your program resets `Execute` at once, it may never look at
them - but the message buffer keeps a copy (see below).

### Reading an ErrorID

The value already tells you who found the problem:

| Value | Found by | Example |
|---|---|---|
| `1` … `19` | the library itself; internal codes that the specification does not define | `5` = `ERR_FUNCTION_NOT_SUPPORTED`, `6` = `ERR_TIMEOUT_CMD`, `8` = `ERR_INVALID_PAR_CMD` |
| `16#00A1` … `16#00AD` | the robot: an error state of the interface, reported in the telegram | `16#00A5` LifeSign timeout seen by the robot |
| `16#80A1` … `16#80AC`, `16#8AAD` | the library: the same interface errors, seen by the PLC (`16#00AD`, connection lost, becomes `16#8AAD`) | `16#80A5` LifeSign timeout seen by the PLC |
| other `16#8xxx`, `16#7xxx`, `16#6xxx` | codes of the specification; the description of the code starts with *Client* (found by the library before or while sending) or *Server* (reported by the robot) | `16#8413` *Client* - ToolNo not available on the RC |

`MESSAGE_CODE_TO_STRING(MessageCode := ...)` returns the description of a code as text, for an HMI
or a log file. What every code means and what to do is in [Error IDs](Reference-ErrorIDs).

Errors that the library finds itself (parameter checks, function not supported, no connection)
are reported **before anything is sent**: the block shows `Error` without ever showing
`CommandBuffered`.

## The RobotTask

The RobotTask has the same error outputs as every block. Its errors concern the whole connection:

| Output / symptom | Meaning |
|---|---|
| `Error` during the start-up, `ErrorAddTxt = '_stepCmd = n'` | the start-up stopped at step *n*; the step order is in [RobotTask and initialization](Concepts-RobotTask#the-start-up-sequence) |
| `ErrorID = 6` (`ERR_TIMEOUT_CMD`) during the start-up | a start-up step got no answer within 5 s |
| `ErrorID = 16#80A5` / `16#00A5` | the LifeSign of one side stopped |
| `ErrorID = 16#80A3` | the configured telegram length does not fit |
| `Initialized` TRUE, `Synchronized` FALSE | data of the robot and of the PLC are not in step (see the warnings of the RobotTask) |
| `InfoID` = `INFO_LIFESIGN_TIMEOUT_TO_SMALL_AND_SET_TO_10MS` | `LifeSignTimeOut` was below 10 ms and was raised |

While the RobotTask is not initialized, every other block ends with `ERR_COMMANDS_NOT_ENABLED`
(`16#8612`). This error is a consequence; look at the RobotTask first.

## The message buffer

All messages - of the robot and of the library's own blocks - end up in one buffer of the axes
group, `AxesGroup.MessageLog.Messages` (also the in-out `MessageLog` of the RobotTask). It is an
array of [AlarmMessage](Structures-AlarmMessage), **newest first**: index 0 is the latest message,
`AxesGroup.MessageLog.MessagesEntries` tells how many are stored (at most 100,
`MESSAGE_LOG_MAX`).

| Member | Meaning |
|---|---|
| `Timestamp` | when the message was created: robot messages carry the clock of the robot, block messages the `SystemTime` input of the RobotTask |
| `MessageType` | who sent it: `RI` (robot interpreter, the SRCI part of the robot), `RC` (robot controller), `RA` (robot arm), `CMD` (a command) |
| `Severity` | `DEBUG`, `INFO`, `WARNING`, `ERROR`, `FATAL_ERROR` |
| `MessageCode` | the code: for `CMD` the ErrorID / WarningID / InfoID of the block, for robot messages the code the robot sends |
| `AcrID`, `CmdType` | for `CMD` messages of a sent command: the register entry and the command type; 0 for messages of the robot; without meaning for a command that was refused before sending |
| `MessageText` | for `CMD`: block type, `[Name]` and the description of the code; for robot messages the text of the robot |

![ca_message_flow](images/figures/ca_message_flow.svg)

**Where the messages come from.**

- **The robot.** During the start-up the RobotTask enables its own instance of
  [MC_ReadMessagesFB](FunctionBlocks-Read-MC_ReadMessagesFB) and keeps it running. The robot sends one message per answer and waits
  until the PLC has acknowledged it with its `MsgID`; then it sends the next. Many messages at once
  therefore arrive one after the other, without loss. The robot sends only messages at or above
  `ParCfg.Rob.Parameter.MessageLevel` (default `WARNING`).
- **The blocks.** When the `ErrorID`, `WarningID` or `InfoID` of a block becomes non-zero, the
  block writes a `CMD` message with its type, its `Name` and the description of the code. This
  also covers errors found before sending, such as a refused parameter.

**Filters.** Two settings decide what ends up in the buffer:

| Setting | Effect |
|---|---|
| `ParCfg.Rob.Parameter.MessageLevel` | sent to the robot at start-up; the robot does not send messages below it. `DEBUG` can produce very many messages |
| `LogLevel` input of the RobotTask (default `INFO`) | the library stores only messages at or above it; `DEACTIVATE` stores none. It also filters the system log, and it is sent to the robot as the level of its server log |

Keep `LogLevel` at `INFO` (or `DEBUG` while you search for a problem). With `WARNING` or `ERROR`
only messages of at least that severity are stored. (Up to library 1.5.5.0 the block messages of
exactly that severity were dropped as well.)

**When the buffer is full**, a new message pushes out the oldest message with the lowest severity
that is below the new one - so warnings make room for errors, and errors are kept longest. If all
stored messages are at least as severe as the new one, the oldest message falls out.

**Clearing.** The buffer and the system log are emptied when a
[GroupReset](FunctionBlocks-General-MC_GroupResetFB) starts (rising edge of its `Execute`). A new
start of the RobotTask does **not** clear them, so the messages from before a lost connection are
still there. If you need a history, copy the messages before you reset, or let your HMI or a
logger store them.

### Reading the buffer

```iecst
VAR
  i          : INT;
  Msg        : AlarmMessage;
  ErrorCount : INT;
  LastError  : STRING(255);
END_VAR

ErrorCount := 0;
FOR i := 0 TO UINT_TO_INT(AxesGroup.MessageLog.MessagesEntries) - 1 DO
  Msg := AxesGroup.MessageLog.Messages[i];              // index 0 = newest
  IF Msg.Severity >= Severity.ERROR THEN
    ErrorCount := ErrorCount + 1;
    IF ErrorCount = 1 THEN
      LastError := Msg.MessageText;                     // newest error for the HMI
    END_IF
  END_IF
END_FOR
```

`ALARM_MESSAGE_TO_STRING(Message := Msg)` turns a message into one line (date, time, type,
severity, code, text), e.g. for a CSV file.

```python
log = client.program.axes_group.MessageLog
for m in log.Messages[:log.MessagesEntries]:             # newest first
    print(m.MessageType.name, m.Severity.name, hex(m.MessageCode), m.MessageText)
```

```cpp
// #include "srci/functions/Convert/TO_STRING/ALARM_MESSAGE_TO_STRING.hpp"
client.call([&] {                                       // between two cycles
    const auto& log = client.program().axes_group.MessageLog;
    for (int i = 0; i < log.MessagesEntries; ++i) {     // newest first
        std::printf("%s\n", ALARM_MESSAGE_TO_STRING(log.Messages[i]).c_str());
    }
});
```

### The system log

`AxesGroup.MessageLog.SystemLogs` (also the in-out `SystemLog` of the RobotTask) holds the last
32 text lines of the library, newest first (`SystemLogEntries`). They describe what the library
did: commands added to the register, responses received, steps of the start-up and of the
synchronization. With `LogLevel = DEBUG` every telegram is logged - useful to analyse a problem,
too much for production and it costs cycle time.

A function block that implements the interface `IMessageLogger` can be connected to the
`ExternalLogger` input of the RobotTask; it then receives every line of the system log
(`AddSystemLog`), for example to write it to a file or to the event logger of the PLC. The message
buffer itself is not forwarded; read it from `AxesGroup.MessageLog`.

## Acknowledging errors

An error of the robot stays pending until it is acknowledged. While it is pending,
`UserData.ErrorPending` is TRUE and many robots refuse to enable the drives or to start motions.

1. Remove the cause (free the robot, close the door, correct the target).
2. Run [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB). It acknowledges the messages in the robot and clears the buffer of
   the PLC.
3. Switch the drives on again with [MC_EnableRobotFB](FunctionBlocks-General-MC_EnableRobotFB) if they were switched off.
4. Continue: an interrupted motion with [MC_GroupContinueFB](FunctionBlocks-BasicMove-MC_GroupContinueFB), otherwise start again.

If the cause is still there, the robot reports the same error again right after the reset. A
GroupReset does not reset the outputs of other blocks; a block keeps its `Error` until its own
`Execute` falls.

## Server logs on the robot

For problems that the messages do not explain, the robot can record more:
[MC_CreateServerLogFB](FunctionBlocks-General-MC_CreateServerLogFB) makes it store a snapshot of its event log, its states and its command
register, and [MC_ReadServerLogFB](FunctionBlocks-General-MC_ReadServerLogFB) transfers such a log line by line into an array of the
PLC. Create the log right after the event; with a trigger (see [Triggers](Concepts-Triggers)) the
robot can even create it at the moment of the event. How detailed the log is depends on the
`LogLevel` that the RobotTask sends at start-up (`UserData.LogLevel` shows it).

Server logs belong to the Core profile, so the library always sends these commands; not every
robot supports them yet. See the page of your robot.

## Logging in Python

The Python client has the same message buffer and system log. In addition, both can go to the
standard `logging` module:

```python
import logging
from srci.api import RobotProgram, SrciClient
from srci.logging_bridge import PythonLogger, forward_rc_messages
from srci.transport import TcpTransport
from srci.types import Severity

logging.basicConfig(level=logging.INFO)
logger = PythonLogger()                       # loggers "srci.plc" (system log) and "srci.rc" (messages)
program = RobotProgram(256, 256, external_logger=logger, log_level=Severity.INFO)
forward_rc_messages(program.axes_group, logger)
client = SrciClient(TcpTransport("192.168.2.10", 5000, 256, 256), program)
```

`log_level` is the `LogLevel` of the RobotTask (see the filters above). `Severity.DEBUG` logs every
telegram and slows the cycle down - use it only to find a problem. A block that ends with an error
raises an exception in `client.execute(...)`; use `check=False` to get the block back and look at
its outputs yourself.

## Logging in C++

The C++ client has the same message buffer and system log, too. To write the system log to a file
or into the log of your application, derive a class from `IMessageLogger` and connect it **before**
the first block is added:

```cpp
class FileLogger : public IMessageLogger {
public:
    void AddMessageLog(const AlarmMessage&) override {}      // not called for the system log
    void AddSystemLog(const STRING<255>& Message) override {  // one line of the system log
        std::fprintf(file_, "%s\n", Message.c_str());
    }

private:
    std::FILE* file_ = std::fopen("srci.log", "w");
};

int main() {
    FileLogger logger;                                       // must live longer than the client
    TcpTransport transport("192.168.2.10", 5000, 256, 256);
    SrciClient client(transport);
    client.program().external_logger = &logger;
    client.program().log_level = Severity::INFO;             // DEBUG logs every telegram: slow
    client.wait_initialized(15.0);
}
```

The logger is called in the cycle thread: keep it short and do not call the client in it. The
messages of the robot are not sent to the logger; read them from the message buffer as shown
[above](#the-message-buffer). A block that ends with an error throws `CommandError` in
`client.execute(...)`; pass `false` as third argument to look at its outputs yourself.

## A diagnosis procedure

1. **Read the block.** `ErrorID`, `ErrorIdEnum`, `ErrorAddTxt`. Use the table
   [above](#reading-an-errorid): was it the library, or the robot?
2. **Look at the RobotTask.** Is it `Initialized`? If not, the block error is only a consequence.
3. **Read the message buffer.** Look at the messages around the time of the error, especially
   messages of type `RA` and `RC`; they often name the real cause.
4. **Check the state of the robot** in [UserData](Concepts-UserData): `ErrorPending`, `Enabled`,
   `OperationMode`, `Interrupted`, `ActualOverride`. Many refusals are due to the wrong mode or
   switched-off drives.
5. **Compare with the robot.** Not every robot supports every function or parameter value
   ([Profiles](Concepts-Profiles), page of your robot).
6. **Go deeper only if needed.** Set `LogLevel` to `DEBUG` for a short time and read the system
   log; create and read a server log.
7. **Fix, acknowledge, retry:** remove the cause, GroupReset, EnableRobot, start again.
8. **Report to the vendor** with the code, the messages, the server log and the identification
   from `UserData` (`RCManufacturer`, `RCFirmwareVersion`, `RCSRCIVersion`, `PLCLibraryVersion`).

## Typical problems

A longer guide by symptom is on the page [Troubleshooting](Troubleshooting); what every code means
and what to do is in [Error IDs](Reference-ErrorIDs).

| Symptom | Usual cause | What to do |
|---|---|---|
| every block ends with `ERR_COMMANDS_NOT_ENABLED` | RobotTask not initialized | check `RobotTask.Error`, connection, telegram length |
| RobotTask: LifeSign timeout (`16#80A5`) | cycle too slow, network jitter, robot busy | increase `LifeSignTimeOut`; check the cycle time of the task |
| RobotTask stays `Initialized` but not `Synchronized` | data differ and the direction is not clear, or arrays too small | check the synchronization modes and the array sizes |
| EnableRobot refused | error pending, wrong operation mode, enabling switch | GroupReset first; check the mode |
| a motion stays `CommandInterrupted` | drives switched off, HoldToRun released, GroupInterrupt | GroupReset → EnableRobot → GroupContinue |
| GroupContinue refused | robot not on its path after jogging | ReturnToPrimary first |
| motion refused with a parameter error of the robot | mode or parameter not supported by this robot (e.g. blending mode, TurnMode) | see the page of your robot under *Robot vendors* |
| blocks report `ERR_FUNCTION_NOT_SUPPORTED` (5) | not in `RCSupportedFunctions` of the robot | check the [profile](Concepts-Profiles) of your robot |
| the message buffer is empty although the robot shows messages | `MessageLevel` too high, `LogLevel` too high or `DEACTIVATE`, or a GroupReset just cleared it | lower the levels; copy messages before GroupReset |
| robot messages are missing in Python `logging` | `forward_rc_messages` not called | see [Logging in Python](#logging-in-python) |
| robot messages are missing in the C++ logger | it only receives the system log | read `axes_group.MessageLog`, see [Logging in C++](#logging-in-c) |

## Known limitations

- When you disable [MC_ReadActualPositionCyclicFB](FunctionBlocks-Read-MC_ReadActualPositionCyclicFB), the robot keeps sending the cyclic data
  until the next initialization. The block reports this once with
  `WARN_CYCLIC_DATA_DISABLED_STILL_ACTIVE` (`16#7303`).
- With `LogLevel` `WARNING` or `ERROR`, block messages of exactly that severity are not stored in
  the message buffer (see the filters above).
