## How it works

Reads values of the **integer registers** of the robot controller: up to 7 registers with one
command. `ParCmd.Index[i]` selects a register number (as numbered by the robot, 1 … 255),
`OutCmd.Values[i]` returns its value as `INT` (16 bit, −32768 … 32767). Leave unused entries at 0.
How many registers a robot has and how they are named in its program is vendor specific – check
the robot documentation.

**When to use it.** Registers are the simple way to exchange numbers with a robot program or with
trigger actions: a part counter, a result code, a recipe number written by the robot. For floating
point values use {{fb MC_ReadRealsFB}}, to write registers {{fb MC_WriteIntegersFB}}.

**ProcessingMode** decides when the robot reads the registers (see
[Sequences](Concepts-Sequences#where-other-commands-go-processingmode)):

- `PARALLEL` (default, `SequenceFlag` `NO_SEQUENCE`): at once, next to the motions.
- `BUFFERED` (`SequenceFlag` `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE`): after the commands before
  it in the sequence, e.g. read a result after a buffered subprogram call. `CommandBuffered` is
  TRUE while it waits.
- `CONTINUOUS`: a new answer whenever one of the registers changes; `Valid` stays TRUE until
  `ProcessingMode` `DEACTIVATE` and a new rising edge of `Execute` end it.
- Trigger modes with `ListenerID` > 0: read when the trigger fires; `InvocationCounter` and
  `OriginID` tell which trigger (see [Triggers](Concepts-Triggers)).

{{figure rd_read_during_motion}}

<!-- parameters -->

## Examples

<!-- st ReadInt -->
ReadInt.ParCmd.Index[0] := 1;
ReadInt.ParCmd.Index[1] := 2;
<!-- done -->
PartCount := ReadInt.OutCmd.Values[0];
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadIntegersFB

block = MC_ReadIntegersFB()
block.ParCmd.Index[0] = 1
block.ParCmd.Index[1] = 2
values = client.execute(block).OutCmd.Values
print(values[:2])
```

### C++

```cpp
MC_ReadIntegersFB block;
block.ParCmd.Index[0] = 1;
block.ParCmd.Index[1] = 2;
const auto& values = client.execute(block).OutCmd.Values;
std::printf("%d %d\n", int(values[0]), int(values[1]));
```

## See also

{{fb MC_WriteIntegersFB}} · {{fb MC_ReadRealsFB}} · {{fb MC_CallSubprogramFB}}
