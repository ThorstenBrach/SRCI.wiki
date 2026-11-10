## How it works

Receives the messages of the robot: errors, warnings and information from the robot interpreter
(RI), the robot controller (RC), the robot arm (RA) and single commands (CMD).

You normally **do not call this block yourself**: {{fb MC_RobotTaskFB}} starts it during the
initialization and keeps it active. All messages end up in `AxesGroup.MessageLog.Messages` (newest first, severe messages are kept longest), where your
program, the HMI or a log file can read them.

- Each message has a type, a severity, an error code, a time stamp and a text.
- `ParCfg.Rob.Parameter.MessageLevel` of the RobotTask chooses the lowest severity the robot sends.
- Each message is acknowledged with its `MsgID`, so none is lost even if many arrive at once.
- `NumberOfActiveErrors` / `NumberOfActiveWarnings` count the messages that are still pending.

<!-- parameters -->

## Examples

The RobotTask runs this block itself; the messages are in the axes group, newest first:

```iecst
FOR i := 0 TO UINT_TO_INT(AxesGroup.MessageLog.MessagesEntries) - 1
DO
  // AxesGroup.MessageLog.Messages[i].Severity, .MessageCode, .MessageText
END_FOR
```

### Python

```python
log = client.program.axes_group.MessageLog
for msg in log.Messages[:log.MessagesEntries]:              # newest first
    print(msg.Severity.name, hex(msg.MessageCode), msg.MessageText)
```

## See also

{{fb MC_RobotTaskFB}} · [Diagnostics](Concepts-Diagnostics)
