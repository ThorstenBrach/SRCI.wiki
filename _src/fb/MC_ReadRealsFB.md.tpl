## How it works

Reads values of the **real (floating point) registers** of the robot controller: up to 7 registers
with one command. `ParCmd.Index[i]` selects a register number (as numbered by the robot, 1 … 255),
`OutCmd.Values[i]` returns its value as `REAL`. Leave unused entries at 0. How many registers a
robot has is vendor specific – check the robot documentation.

**When to use it.** Exchange measured or calculated values with a robot program or a trigger
action, e.g. a height measured by the robot, an offset or a process value. For whole numbers use
{{fb MC_ReadIntegersFB}}, to write registers {{fb MC_WriteRealsFB}}.

`Index[i]` selects the register, `Values[i]` carries its value; the robot program or a trigger
action uses the same registers:

{{figure fc_registers}}

**ProcessingMode** (see [Sequences](Concepts-Sequences#where-other-commands-go-processingmode)):

- `PARALLEL` (default, `SequenceFlag` `NO_SEQUENCE`): at once, next to the motions.
- `BUFFERED` (`SequenceFlag` `PRIMARY_SEQUENCE` / `SECONDARY_SEQUENCE`): after the commands before
  it in the sequence – the value as it is when the robot gets there. `CommandBuffered` is TRUE while
  it waits.
- `CONTINUOUS`: a new answer whenever one of the registers changes; `Valid` stays TRUE until
  `ProcessingMode` `DEACTIVATE` and a new rising edge of `Execute` end it.
- Trigger modes with `ListenerID` > 0: read when the trigger fires; `InvocationCounter` and
  `OriginID` tell which trigger (see [Triggers](Concepts-Triggers)).

The behaviour over time is the same as for {{fb MC_ReadIntegersFB}} (figure there).

<!-- parameters -->

## Examples

<!-- st ReadReal -->
ReadReal.ParCmd.Index[0] := 1;
<!-- done -->
MeasuredHeight := ReadReal.OutCmd.Values[0];
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadRealsFB

block = MC_ReadRealsFB()
block.ParCmd.Index[0] = 1
block.ParCmd.Index[1] = 2
values = client.execute(block).OutCmd.Values
print(values[:2])
```

### C++

```cpp
MC_ReadRealsFB block;
block.ParCmd.Index[0] = 1;
block.ParCmd.Index[1] = 2;
const auto& values = client.execute(block).OutCmd.Values;
std::printf("%.3f %.3f\n", values[0], values[1]);
```

## See also

{{fb MC_WriteRealsFB}} · {{fb MC_ReadIntegersFB}}
