## How it works

Receives the **messages of the robot**: errors, warnings and information from the robot interface
(RI), the robot controller (RC), the robot arm (RA) and single commands (CMD). Each message has a
type (`MsgType`), a severity, an error code, a time stamp and a text.

You normally **do not call this block yourself**: the {{fb MC_RobotTaskFB}} enables its own
instance during the initialization and keeps it enabled while the connection is up. All messages
end up in the message buffer of the axes group, `AxesGroup.MessageLog.Messages` (also the output
`MessageLog` of the RobotTask), where your program, the HMI or a log file can read them:

- **newest first**: index 0 is the latest message, `MessagesEntries` tells how many are stored;
- when the buffer is full, the oldest message of the lowest severity is removed first, so severe
  messages are kept longest.

The way of the messages into the buffer of the axes group:

{{figure ca_message_flow}}

**How the transfer works.** The robot sends one message per answer and waits until the PLC
acknowledges it with its `MsgID`; only then it sends the next one. So no message is lost, even if
many arrive at once – they just come in one after the other. `NumberOfActiveErrors` /
`NumberOfActiveWarnings` count the messages that are still pending on the robot.

**Message level.** `ParCfg.Rob.Parameter.MessageLevel` of the RobotTask chooses the lowest
severity the robot sends (`DEBUG`, `INFO`, `WARNING` or `ERROR`). Use `INFO` or `WARNING` in
production; `DEBUG` can produce many messages.

The `MsgID` acknowledgement only confirms the transfer; it does not reset an error on the robot.
To acknowledge robot errors use {{fb MC_GroupResetFB}}. The messages of the library itself go to
the same buffer; see [Diagnostics](Concepts-Diagnostics#the-message-buffer).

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

### C++

```cpp
client.call([&] {
    const auto& log = client.program().axes_group.MessageLog;
    for (int i = 0; i < log.MessagesEntries; ++i) {             // newest first
        const AlarmMessage& msg = log.Messages[i];
        std::printf("%s 16#%08X %s\n", SEVERITY_TO_STRING(msg.Severity, false).c_str(), unsigned(msg.MessageCode),
                    msg.MessageText.c_str());
    }
});
```

## See also

{{fb MC_RobotTaskFB}} · {{fb MC_GroupResetFB}} · [Diagnostics](Concepts-Diagnostics) · [RobotTask and initialization](Concepts-RobotTask#the-start-up-sequence)
