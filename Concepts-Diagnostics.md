# Diagnostics

## Outputs of every block

| Output | Meaning |
|---|---|
| `Error` / `ErrorID` | the command failed; `ErrorID` is the code of the specification (`16#8xxx` = error) |
| `ErrorIdEnum` | the same code as an enumeration value with a readable name ([RobotLibraryErrorIdEnum](Enumerations-RobotLibraryErrorIdEnum)) |
| `ErrorAddTxt` | additional text of the library (e.g. which parameter is invalid) |
| `WarningID` / `WarningIdEnum` | the command worked, but something is not as expected (`16#7xxx`) |
| `InfoID` / `InfoIdEnum` | information (`16#6xxx`) |

The IDs stay until the next rising edge of `Execute` / `Enable`. Who reported the error is part
of the code: errors found by the library before sending (parameter checks, no connection) and errors
returned by the robot controller use different ranges; the enumeration names both.

## The message buffer

All messages – of the robot (sent by [MC_ReadMessagesFB](FunctionBlocks-Read-MC_ReadMessagesFB), which runs automatically) and of the
library itself – end up in `AxesGroup.MessageLog.Messages`: newest first, with time stamp, type
(RI / RC / RA / CMD), severity, code, text and the command it belongs to. When the buffer is full,
the oldest message of the lowest severity is dropped, so errors are kept longest.

- `ParCfg.Rob.Parameter.MessageLevel` of the RobotTask chooses which messages the robot sends.
- [MC_GroupResetFB](FunctionBlocks-General-MC_GroupResetFB) acknowledges the errors and clears the buffer.
- In Python the messages can also go to the `logging` module (see the
  [Python getting started](GettingStarted-Python)).

```python
log = client.program.axes_group.MessageLog
for m in log.Messages[:log.MessagesEntries]:
    print(m.Severity.name, hex(m.MessageCode), m.MessageText)
```

## Typical problems

A longer guide by symptom is on the page [Troubleshooting](Troubleshooting); what every code means
and what to do is in [Error IDs](Reference-ErrorIDs).

| Symptom | Usual cause | What to do |
|---|---|---|
| every block ends with `ERR_COMMANDS_NOT_ENABLED` | RobotTask not initialized | check `RobotTask.Error`, connection, telegram length |
| RobotTask: connection lost (LifeSign) | cycle too slow, network jitter, robot busy | increase `LifeSignTimeOut`; check the cycle time of the task |
| RobotTask stays `Initialized` but not `Synchronized` | data differ and the direction is not clear, or arrays too small | check the synchronization modes and the array sizes |
| EnableRobot refused | error pending, wrong operation mode, enabling switch | GroupReset first; check the mode |
| a motion stays `CommandInterrupted` | drives switched off, HoldToRun released, GroupInterrupt | GroupReset → EnableRobot → GroupContinue |
| GroupContinue refused | robot not on its path after jogging | ReturnToPrimary first |
| motion refused with a parameter error of the robot | mode or parameter not supported by this robot (e.g. blending mode, TurnMode) | see the page of your robot under *Robot vendors* |
| blocks report "function not supported" | not in `RCSupportedFunctions` of the robot | check the [profile](Concepts-Profiles) of your robot |
