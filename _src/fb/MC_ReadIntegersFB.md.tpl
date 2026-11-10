## How it works

Reads values of the integer register of the robot controller. Up to 7 values entries at once: `ParCmd.Index[i]` selects
a register number, `OutCmd.Values[i]` returns the value. Unused entries have `Index` 0.

- `ProcessingMode`: once (*buffered* in the sequence, i.e. after the motions before it, or
  *parallel*, at once) or *continuous* – then the values are updated whenever they change and `Valid`
  stays TRUE until the block is set to *deactivate*.
- As a trigger action (`ListenerID` > 0) the command is executed when the trigger fires, see
  [Triggers](Concepts-Triggers).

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

## See also

{{fb MC_WriteIntegersFB}} · {{fb MC_ReadRealsFB}}
