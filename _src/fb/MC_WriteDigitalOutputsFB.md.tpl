## How it works

Switches **digital outputs of the robot controller** – for example a gripper valve, a vacuum
generator or a signal lamp wired to the robot. Up to 5 output bytes (40 outputs) are written with one
command: entry `i` addresses byte `ParCmd.Index[i]`, `ParCmd.OutputBitmask[i]` says which bits of
that byte may change, and `ParCmd.Values[i]` gives their new state.

{{figure gen_digital_outputs}}

**The bit mask** protects the neighbours: only the bits that are 1 in `OutputBitmask[i]` take the
value from `Values[i]`; all other outputs of the byte keep their state, whatever `Values[i]` says.
So two parts of the program can switch different outputs of the same byte without knowing of each
other.

- Every entry you use (`Index[i]` > 0) needs a mask that is not 0; otherwise the robot reports the
  info `16#6D52`. Unused entries keep `Index`, `OutputBitmask` and `Values` at 0 (a mask with
  `Index` 0 gives `16#6D53`). Depending on the robot the command then ends with an error.
- Address each byte only once per command.
- To read the outputs back, use {{fb MC_ReadDigitalOutputsFB}}.

**When the outputs switch** (`ProcessingMode`, `SequenceFlag`):

| ProcessingMode | `SequenceFlag` | The outputs switch ... |
|---|---|---|
| `PARALLEL` (default) | `NO_SEQUENCE` (default) | at once, also while the robot moves |
| `BUFFERED` / `ABORTING` | `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE` | when the motions before the command in the sequence are done – e.g. open the gripper after the robot reached the place position |
| `CONTINUOUS` | `NO_SEQUENCE` | at once, and again after every change of `ParCmd` (`ParameterAccepted` confirms each change) until the block is executed again with `DEACTIVATE` |
| `TRIGGER_ONCE`, `TRIGGER_MULTIPLE`, `TRIGGER_CONTINUOUS` | `NO_SEQUENCE` | when the trigger with `EmitterID` = `ParCmd.ListenerID` fires, e.g. at a point of the path – see [Triggers](Concepts-Triggers) |

A `SequenceFlag` that does not fit the mode, or a `ListenerID` > 0 without a trigger mode (and the
other way round), is refused by the block. `HighPriority` puts the command at the front of its
buffer. `OutCmd.InvocationCounter` counts how often a trigger has executed the command.

<!-- parameters -->

## Examples

<!-- st Dout -->
Dout.ParCmd.Index[0]         := 1;
Dout.ParCmd.OutputBitmask[0] := 2#0000_0001;       // only output 1 of byte 1
Dout.ParCmd.Values[0]        := 2#0000_0001;       // switch it on
<!-- /st -->

Open the gripper in the sequence, right after the motion before it:

```iecst
Dout.ProcessingMode          := ProcessingMode.BUFFERED;
Dout.SequenceFlag            := SequenceFlag.PRIMARY_SEQUENCE;
Dout.ParCmd.Index[0]         := 1;
Dout.ParCmd.OutputBitmask[0] := 2#0000_0110;       // outputs 2 and 3 of byte 1
Dout.ParCmd.Values[0]        := 2#0000_0100;       // 2 off, 3 on
```

### Python

```python
from srci.fb import MC_WriteDigitalOutputsFB
from srci.types import ProcessingMode, SequenceFlag

block = MC_WriteDigitalOutputsFB()
block.ParCmd.Index[0] = 1
block.ParCmd.OutputBitmask[0] = 0b0000_0001   # only output 1 of byte 1
block.ParCmd.Values[0] = 0b0000_0001          # switch it on
client.execute(block)

# in the sequence, after the motions sent before
block.ProcessingMode = ProcessingMode.BUFFERED
block.SequenceFlag = SequenceFlag.PRIMARY_SEQUENCE
block.ParCmd.Values[0] = 0b0000_0000          # switch it off
client.execute(block)
```

### C++

```cpp
MC_WriteDigitalOutputsFB block;
block.ParCmd.Index[0] = 1;
block.ParCmd.OutputBitmask[0] = 0b0000'0001;  // only output 1 of byte 1
block.ParCmd.Values[0] = 0b0000'0001;         // switch it on
client.execute(block);

// in the sequence, after the motions sent before
block.ProcessingMode = ProcessingMode::BUFFERED;
block.SequenceFlag = SequenceFlag::PRIMARY_SEQUENCE;
block.ParCmd.Values[0] = 0b0000'0000;         // switch it off
client.execute(block);
```

## See also

{{fb MC_ReadDigitalOutputsFB}} · [Triggers](Concepts-Triggers) ·
[Sequences](Concepts-Sequences#where-other-commands-go-processingmode)
