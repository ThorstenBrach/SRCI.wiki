## How it works

Writes values into the **real (floating point) registers** of the robot controller – for example an
offset in [mm], a process value or a speed for the robot's own program. Up to 7 registers are written
with one command: `ParCmd.Index[i]` selects the register, `ParCmd.Values[i]` is the new value. It
works like {{fb MC_WriteIntegersFB}}, only with REAL values.

- Unused entries keep `Index` 0 and `Values` 0.0; a value for index 0 gives the info `16#6D51`.
- The block refuses values that are not a valid number (for example NaN).
- Which register numbers exist depends on the robot (see the vendor pages). The robot refuses
  numbers it does not have. To read the registers use {{fb MC_ReadRealsFB}}.

`Index[i]` selects the register, `Values[i]` carries its value; the robot program or a trigger
action uses the same registers:

{{figure fc_registers}}

**When the registers are written** (`ProcessingMode`, `SequenceFlag`):

- `PARALLEL` (default, with `NO_SEQUENCE`): at once, also while the robot moves.
- `BUFFERED` / `ABORTING` with `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE`: in the sequence, after the
  motions before it.
- `CONTINUOUS`: the robot follows every change of `Index` and `Values` (`ParameterAccepted` confirms
  each change) until the block is executed with `DEACTIVATE`.
- `TRIGGER_ONCE`, `TRIGGER_MULTIPLE`, `TRIGGER_CONTINUOUS` with `ListenerID` > 0: when a trigger fires,
  see [Triggers](Concepts-Triggers).

A `SequenceFlag` or `ListenerID` that does not fit the mode is refused by the block. `HighPriority`
puts the command at the front of its buffer.

<!-- parameters -->

## Examples

<!-- st WriteReal -->
WriteReal.ParCmd.Index[0]  := 1;
WriteReal.ParCmd.Values[0] := 12.5;
<!-- /st -->

### Python

```python
from srci.fb import MC_WriteRealsFB

block = MC_WriteRealsFB()
block.ParCmd.Index[0] = 1
block.ParCmd.Values[0] = 12.5
client.execute(block)
```

### C++

```cpp
MC_WriteRealsFB block;
block.ParCmd.Index[0] = 1;
block.ParCmd.Values[0] = 12.5F;
client.execute(block);
```

## See also

{{fb MC_ReadRealsFB}} · {{fb MC_WriteIntegersFB}} · [Sequences](Concepts-Sequences#where-other-commands-go-processingmode)
