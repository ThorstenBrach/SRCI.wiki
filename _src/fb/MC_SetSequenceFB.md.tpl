## How it works

Switches the robot between its two [sequences](Concepts-Sequences): the **primary sequence** with
the normal program and the **secondary sequence** for temporary motions while the program is paused.
The commands waiting in the primary sequence are kept while the secondary one is active.

**When to use it:** when you want to run your own motions in the secondary sequence – for example
move to a service position and back – without losing the queued program. Usually you do not need
it: {{fb MC_GroupJogFB}} and {{fb MC_ReturnToPrimaryFB}} switch to the secondary sequence and back
on their own. To only pause the program, use {{fb MC_GroupInterruptFB}}.

**Over time:**

- **Primary → secondary** (`TargetSequence` = `SECONDARY_SEQUENCE`): the primary sequence is
  interrupted as with GroupInterrupt. `Active` is TRUE while the robot brakes on its path, `Done`
  when it stands and the secondary sequence is active (`UserData.SecondarySequenceActive`). The
  interrupted motion shows `CommandInterrupted`, the waiting ones stay `CommandBuffered`.
- Now motion blocks with `SequenceFlag` = `SECONDARY_SEQUENCE` are accepted. Before that the robot
  refuses them.
- **Secondary → primary** (`TargetSequence` = `PRIMARY_SEQUENCE`): all commands still in the
  secondary sequence are deleted. The primary sequence stays interrupted until
  {{fb MC_GroupContinueFB}}.

{{figure gen_set_sequence}}

**Pitfalls:**

- `TargetSequence` must be set; the default `NO_SEQUENCE` is refused by the block
  (`ERR_INVALID_PAR_CMD`).
- GroupContinue is refused while the robot is away from the path of the primary sequence
  (`UserData.InPrimaryPos` FALSE). Bring it back with a motion in the secondary sequence or with
  ReturnToPrimary before you continue.
- Switching while a motion block of the other sequence is still `Busy` deletes or pauses its
  command.
- On some robots ReturnToPrimary works only when GroupJog switched to the secondary sequence itself,
  not after SetSequence. The vendor pages list what is known.

<!-- parameters -->

## Examples

<!-- st SetSeq -->
SetSeq.ParCmd.TargetSequence := SequenceFlag.SECONDARY_SEQUENCE;
<!-- /st -->

### Python

```python
from srci.fb import MC_GroupContinueFB, MC_MoveLinearAbsoluteFB, MC_SetSequenceFB
from srci.types import SequenceFlag

seq = MC_SetSequenceFB()
seq.ParCmd.TargetSequence = SequenceFlag.SECONDARY_SEQUENCE
client.execute(seq)                              # primary sequence interrupted

away = MC_MoveLinearAbsoluteFB()                 # set its position as usual
away.SequenceFlag = SequenceFlag.SECONDARY_SEQUENCE
client.execute(away)
# ... and back to the interruption point in the same way ...

seq.ParCmd.TargetSequence = SequenceFlag.PRIMARY_SEQUENCE
client.execute(seq)                              # back; the primary sequence is still interrupted
client.execute(MC_GroupContinueFB())             # the program goes on
```

### C++

```cpp
MC_SetSequenceFB seq;
seq.ParCmd.TargetSequence = SequenceFlag::SECONDARY_SEQUENCE;
client.execute(seq);                             // primary sequence interrupted

MC_MoveLinearAbsoluteFB away;                    // set its position as usual
away.SequenceFlag = SequenceFlag::SECONDARY_SEQUENCE;
client.execute(away);
// ... and back to the interruption point in the same way ...

seq.ParCmd.TargetSequence = SequenceFlag::PRIMARY_SEQUENCE;
client.execute(seq);                             // back; the primary sequence is still interrupted
client.execute<MC_GroupContinueFB>();            // the program goes on
```

## See also

[Sequences](Concepts-Sequences) · {{fb MC_GroupInterruptFB}} · {{fb MC_GroupContinueFB}} ·
{{fb MC_ReturnToPrimaryFB}} · {{fb MC_GroupJogFB}}
