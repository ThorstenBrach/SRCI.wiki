## How it works

Reads a **server log** of the robot controller into the array `LogFile`, one text line (CSV) per
element. The first line is the header of the log.

- `ParCmd.ServerLogID` selects the log: `-1` (default) the latest, `> 0` the one created with
  {{fb MC_CreateServerLogFB}}.
- `StartLine` is the first line to transfer (1 = header); `ContextFilter` limits the lines to some
  contexts (all 0: no filter).
- The block ends with `Done` when the end of the log is reached (`EndOfLogReached`) or when
  `LogFile` is full. Then `ReceivedLogLines` lines are in `LogFile`; to read on, execute it again
  with `StartLine` = `LogLine` + 1.
- `AvailableLogLines` / `AvailableFilteredLogLines` tell how long the log is, `Progress` how much
  is transferred.
- A log can be long and the transfer takes many cycles. Size `LogFile` to what you really want to
  see.
- The command runs in the parallel buffer: it works while motions are running and without power.

<!-- parameters -->

## Examples

```iecst
VAR
  LogLines : ARRAY [1..200] OF STRING(RobotLibraryParameter.LOG_LINE_LEN);
  ReadLog  : MC_ReadServerLogFB;
END_VAR

ReadLog.ParCmd.ServerLogID := LastLogID;     // from MC_CreateServerLogFB
ReadLog(AxesGroup := AxesGroup, Execute := ReadLogStart, LogFile := LogLines);
IF ReadLog.Done THEN
  ReadLogStart := FALSE;                      // ReadLog.OutCmd.ReceivedLogLines lines in LogLines
END_IF
```

### Python

```python
from srci.fb import MC_ReadServerLogFB

read = MC_ReadServerLogFB()
read.ParCmd.ServerLogID = log_id
read.LogFile = [""] * 200
client.execute(read, timeout=60.0)
for line in read.LogFile[: read.OutCmd.ReceivedLogLines]:
    print(line)
```

## See also

{{fb MC_CreateServerLogFB}} · {{fb MC_ReadMessagesFB}} · [Diagnostics](Concepts-Diagnostics)
