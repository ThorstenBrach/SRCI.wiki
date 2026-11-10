## How it works

Writes values into the real (floating point) register of the robot controller. Up to 7 values entries at once: `ParCmd.Index[i]` selects
a register number, `ParCmd.Values[i]` is the new value. Unused entries have `Index` 0.

- `ProcessingMode`: once (*buffered* in the sequence, i.e. after the motions before it, or
  *parallel*, at once) or *continuous* – then the robot follows changes of `Index` and `Values`
  (`ParameterAccepted` confirms each change) until the block is set to *deactivate*.
- As a trigger action (`ListenerID` > 0) the command is executed when the trigger fires, see
  [Triggers](Concepts-Triggers).
- `HighPriority` puts the command at the front of its buffer (only for parallel or continuous
  processing).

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

## See also

{{fb MC_ReadRealsFB}} · {{fb MC_WriteIntegersFB}}
