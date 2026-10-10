## How it works

Switches between the two sequences of the robot. Normally you do not need it: jogging and
{{fb MC_ReturnToPrimaryFB}} use the secondary sequence on their own.

- `TargetSequence` must be set; the default *NO_SEQUENCE* is rejected.
- **Primary → secondary:** the primary sequence is interrupted (as with
  {{fb MC_GroupInterruptFB}}); `Active` while the robot brakes, `Done` when it stands.
- **Secondary → primary:** all commands of the secondary sequence are deleted; the primary
  sequence stays interrupted until {{fb MC_GroupContinueFB}}.

<!-- parameters -->

## Examples

### Structured Text

```iecst
SetSeq.ParCmd.TargetSequence := SequenceFlag.SECONDARY_SEQUENCE;
SetSeq(Execute := ToSecondary, AxesGroup := AxesGroup);
```

### Python

```python
from srci.fb import MC_SetSequenceFB
from srci.types import SequenceFlag

seq = MC_SetSequenceFB()
seq.ParCmd.TargetSequence = SequenceFlag.SECONDARY_SEQUENCE
client.execute(seq)
```

## See also

[Sequences](Concepts-Sequences) · {{fb MC_GroupInterruptFB}}
