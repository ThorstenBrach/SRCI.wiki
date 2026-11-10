## How it works

Reads the current state of digital outputs of the robot controller. Up to 5 bytes (40 outputs) entries at once: `ParCmd.Index[i]` selects
a byte address, `OutCmd.Values[i]` returns the value. Unused entries have `Index` 0.

- `ProcessingMode`: once (*buffered* in the sequence, i.e. after the motions before it, or
  *parallel*, at once) or *continuous* – then the values are updated whenever they change and `Valid`
  stays TRUE until the block is set to *deactivate*.
- As a trigger action (`ListenerID` > 0) the command is executed when the trigger fires, see
  [Triggers](Concepts-Triggers).

<!-- parameters -->

## Examples

<!-- st Dout -->
Dout.ParCmd.Index[0] := 1;
<!-- done -->
GripperClosed := Dout.OutCmd.Values[0].0;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadDigitalOutputsFB

block = MC_ReadDigitalOutputsFB()
block.ParCmd.Index[0] = 1
block.ParCmd.Index[1] = 2
values = client.execute(block).OutCmd.Values
print(f"byte 1: {values[0]:08b}")
```

## See also

{{fb MC_WriteDigitalOutputsFB}} · {{fb MC_ReadDigitalInputsFB}}
