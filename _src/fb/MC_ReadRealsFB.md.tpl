## How it works

Reads values of the real (floating point) register of the robot controller. Up to 7 values entries at once: `ParCmd.Index[i]` selects
a register number, `OutCmd.Values[i]` returns the value. Unused entries have `Index` 0.

- `ProcessingMode`: once (*buffered* in the sequence, i.e. after the motions before it, or
  *parallel*, at once) or *continuous* – then the values are updated whenever they change and `Valid`
  stays TRUE until the block is set to *deactivate*.
- As a trigger action (`ListenerID` > 0) the command is executed when the trigger fires, see
  [Triggers](Concepts-Triggers).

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

## See also

{{fb MC_WriteRealsFB}} · {{fb MC_ReadIntegersFB}}
