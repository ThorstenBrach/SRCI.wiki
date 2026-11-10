## How it works

Writes digital outputs of the robot controller. Up to 5 bytes (40 outputs) entries at once: `ParCmd.Index[i]` selects
a byte address, `ParCmd.Values[i]` is the new value. Unused entries have `Index` 0.

- **`OutputBitmask[i]`** says which bits of the byte may be changed; the others keep their state.
  This prevents switching neighbouring outputs of the same module by accident. Each output may be
  addressed only once.
- A typical use is a gripper output switched exactly at a point of the path: send the block as a
  trigger action with `ListenerID` and let the motion trigger it.
- `ProcessingMode`: once (*buffered* in the sequence, i.e. after the motions before it, or
  *parallel*, at once) or *continuous* – then the robot follows changes of `Index` and `Values`
  (`ParameterAccepted` confirms each change) until the block is set to *deactivate*.
- As a trigger action (`ListenerID` > 0) the command is executed when the trigger fires, see
  [Triggers](Concepts-Triggers).
- `HighPriority` puts the command at the front of its buffer (only for parallel or continuous
  processing).

<!-- parameters -->

## Examples

<!-- st Dout -->
Dout.ParCmd.Index[0]         := 1;
Dout.ParCmd.OutputBitmask[0] := 2#0000_0001;       // only output 1 of byte 1
Dout.ParCmd.Values[0]        := 2#0000_0001;       // switch it on
<!-- /st -->

### Python

```python
from srci.fb import MC_WriteDigitalOutputsFB

block = MC_WriteDigitalOutputsFB()
block.ParCmd.Index[0] = 1
block.ParCmd.OutputBitmask[0] = 0b0000_0001   # only output 1 of byte 1
block.ParCmd.Values[0] = 0b0000_0001          # switch it on
client.execute(block)
```

## See also

{{fb MC_ReadDigitalOutputsFB}} · [Triggers](Concepts-Triggers)
