## How it works

Reads digital inputs of the robot controller. Up to 5 bytes (40 inputs) entries at once: `ParCmd.Index[i]` selects
a byte address (1 = inputs 1 … 8 of that byte, as numbered by the robot), `OutCmd.Values[i]` returns the value. Unused entries have `Index` 0.

- `ProcessingMode`: once (*buffered* in the sequence, i.e. after the motions before it, or
  *parallel*, at once) or *continuous* – then the values are updated whenever they change and `Valid`
  stays TRUE until the block is set to *deactivate*.
- As a trigger action (`ListenerID` > 0) the command is executed when the trigger fires, see
  [Triggers](Concepts-Triggers).

<!-- parameters -->

## Examples

<!-- st Din -->
Din.ParCmd.Index[0] := 1;                          // byte 1
Din.ParCmd.Index[1] := 2;                          // byte 2
<!-- done -->
PartPresent := Din.OutCmd.Values[0].0;             // input 1 of byte 1
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadDigitalInputsFB

block = MC_ReadDigitalInputsFB()
block.ParCmd.Index[0] = 1
block.ParCmd.Index[1] = 2
values = client.execute(block).OutCmd.Values
print(f"byte 1: {values[0]:08b}, byte 2: {values[1]:08b}")
```

## See also

{{fb MC_ReadDigitalOutputsFB}} · {{fb MC_WriteDigitalOutputsFB}} · {{fb MC_SetTriggerRegisterFB}}
