## How it works

Writes values into the **integer registers** of the robot controller. Registers are a simple way to
exchange numbers with a program or a configuration on the robot – a part type, a counter, a recipe
number, a status code for the robot's own logic. Up to 7 registers are written with one command:
`ParCmd.Index[i]` selects the register, `ParCmd.Values[i]` (INT, −32768 … 32767) is the new value.

- Unused entries keep `Index` 0 **and** `Values` 0; a value for index 0 gives the info `16#6D51`.
- Which register numbers exist depends on the robot (see the vendor pages). The robot refuses
  numbers it does not have.
- For floating point values use {{fb MC_WriteRealsFB}}; to read registers use
  {{fb MC_ReadIntegersFB}}. Registers can also start a trigger, see {{fb MC_SetTriggerRegisterFB}}.

`Index[i]` selects the register, `Values[i]` carries its value; the robot program or a trigger
action uses the same registers:

{{figure fc_registers}}

**When the registers are written** (`ProcessingMode`, `SequenceFlag`):

- `PARALLEL` (default, with `NO_SEQUENCE`): at once, also while the robot moves.
- `BUFFERED` / `ABORTING` with `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE`: in the sequence, after the
  motions before it – e.g. count a part when the robot has placed it.
- `CONTINUOUS`: the robot follows every change of `Index` and `Values` (`ParameterAccepted` confirms
  each change) until the block is executed with `DEACTIVATE`.
- `TRIGGER_ONCE`, `TRIGGER_MULTIPLE`, `TRIGGER_CONTINUOUS` with `ListenerID` > 0: when a trigger fires,
  see [Triggers](Concepts-Triggers).

A `SequenceFlag` or `ListenerID` that does not fit the mode is refused by the block. `HighPriority`
puts the command at the front of its buffer.

<!-- parameters -->

## Examples

<!-- st WriteInt -->
WriteInt.ParCmd.Index[0]  := 1;
WriteInt.ParCmd.Values[0] := 42;
<!-- /st -->

### Python

```python
from srci.fb import MC_WriteIntegersFB

block = MC_WriteIntegersFB()
block.ParCmd.Index[0] = 1
block.ParCmd.Values[0] = 42
client.execute(block)
```

### C++

```cpp
MC_WriteIntegersFB block;
block.ParCmd.Index[0] = 1;
block.ParCmd.Values[0] = 42;
client.execute(block);
```

## See also

{{fb MC_ReadIntegersFB}} · {{fb MC_WriteRealsFB}} · [Sequences](Concepts-Sequences#where-other-commands-go-processingmode)
