## How it works

Writes values into the integer register of the robot controller. Up to 7 values entries at once: `ParCmd.Index[i]` selects
a register number, `ParCmd.Values[i]` is the new value. Unused entries have `Index` 0.

- Registers are a simple way to exchange numbers with a program on the robot controller, e.g. a part
  type or a counter.
- `ProcessingMode`: once (*buffered* in the sequence, i.e. after the motions before it, or
  *parallel*, at once) or *continuous* – then the robot follows changes of `Index` and `Values`
  (`ParameterAccepted` confirms each change) until the block is set to *deactivate*.
- As a trigger action (`ListenerID` > 0) the command is executed when the trigger fires, see
  [Triggers](Concepts-Triggers).
- `HighPriority` puts the command at the front of its buffer (only for parallel or continuous
  processing).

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

## See also

{{fb MC_ReadIntegersFB}} · {{fb MC_WriteRealsFB}}
