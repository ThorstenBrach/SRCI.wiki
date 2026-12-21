## How it works

Reads a **server log** of the robot controller into the array `LogFile`, one text line (CSV) per
element. The first line of a log is its header. The log itself is created with
{{fb MC_CreateServerLogFB}}; this block only transfers it to the PLC, where you can show it on an
HMI or store it in a file.

**Which part of which log:**

- `ParCmd.ServerLogID` selects the log: `-1` (default) the latest, `0` the oldest, `> 0` the one
  with this ID (`OutCmd.ServerLogID` of CreateServerLog). Values below `-1` are refused.
- `StartLine` is the first line to transfer (1 = header, 0 is refused).
- `ContextFilter` limits the lines to some contexts (all 0: no filter).
- `ExportMode` must stay 0 (output to `LogFile`); the export to a file on the robot is not supported.

**Over time:** the transfer takes many cycles, because the log arrives piece by piece. `Progress`
[%] shows how far it is. The block ends with `Done` when the end of the log is reached
(`EndOfLogReached`) or when `LogFile` is full. Then `ReceivedLogLines` lines are in `LogFile` and
`LogLine` is the number of the last line received. To read on, execute the block again with
`StartLine` = `LogLine` + 1.

{{figure fa_server_log}}

In the animation the log has 12 lines and `LogFile` has room for 8: the block ends with `Done` when
`LogFile` is full, `Progress` stops at 67 %, and the next call starts with `StartLine` = 9.

**Pitfalls:**

- `AvailableLogLines` / `AvailableFilteredLogLines` tell how long the log is. A log can be long;
  size `LogFile` to what you really want to see.
- A line longer than `LOG_LINE_LEN` (library parameter) is cut; the library writes a note to the
  system log.
- The command runs in parallel to the motions and with low priority, so other commands go first.
  It works while the robot moves and with the drives off.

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

### C++

```cpp
std::vector<STRING<1023>> lines(200);              // must live until the block is done
MC_ReadServerLogFB read;
read.ParCmd.ServerLogID = log_id;
read.LogFile = {lines.data(), 0, 199};
client.execute(read, 60.0);
for (unsigned i = 0; i < read.OutCmd.ReceivedLogLines; ++i) std::printf("%s\n", lines[i].c_str());
```

## See also

{{fb MC_CreateServerLogFB}} · {{fb MC_ReadMessagesFB}} · [Diagnostics](Concepts-Diagnostics)
