## How it works

A **trigger function fired by the program**: the rising edge of `Execute` fires `EmitterID` and
starts (positive ID) or stops (negative ID) all actions with this `ListenerID`. Use it when the
moment is decided by the PLC – or by the position of the command in the sequence – rather than by a
signal of the robot.

`ProcessingMode` decides when it fires:

| `ProcessingMode` | Fires | `SequenceFlag` |
|---|---|---|
| `TRIGGER_ONCE` (default) | at once, next to the motions | `NO_SEQUENCE` (default) |
| `TRIGGER_BUFFERED` | when the sequence reaches it – after the motions sent before it | `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE` |
| `TRIGGER_ABORTING` | like buffered, but the sequence is emptied first | `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE` |

With `TRIGGER_BUFFERED` this is the simplest way to switch something **exactly between two
motions** without stopping the program in the PLC: send motion 1, this block, motion 2 – the robot
fires the trigger when motion 1 is done and goes on with motion 2. Several actions with the same
`ListenerID` can be started together, and a negative ID stops them again (e.g. a continuous
action).

{{figure fa_user_trigger}}

Both cases send the same three commands at the same time. With `TRIGGER_ONCE` the output switches
during motion 1; with `TRIGGER_BUFFERED` it switches when motion 1 is done.

Behaviour: `CommandBuffered` when the robot controller has accepted the block, `Done` when the
trigger has fired. In the sequence it behaves like any sequence command: `CommandInterrupted` while
the sequence is interrupted, `CommandAborted` if it is aborted before it fires (see
[Function block behavior](Concepts-FunctionBlockBehavior)). `OutCmd.FollowID` identifies this
trigger in the `OriginID` of the actions.

Points to watch:

- The default `EmitterID` 0 does not connect anything – set it.
- The combination of `ProcessingMode` and `SequenceFlag` must fit (table above); otherwise the
  library refuses the command (`ERR_SEQFLAG_INVALID_IN_PROC_MODE`).
- Send the actions before you fire.

<!-- parameters -->

## Examples

<!-- st UserTrig -->
UserTrig.ParCmd.EmitterID := 7;
<!-- /st -->

### Python

```python
from srci.fb import MC_SetTriggerUserFB
from srci.types import ProcessingMode, SequenceFlag

fire = MC_SetTriggerUserFB()
fire.ParCmd.EmitterID = 7
client.execute(fire)                     # fires at once

between = MC_SetTriggerUserFB()          # fires after the motions sent before it
between.ProcessingMode = ProcessingMode.TRIGGER_BUFFERED
between.SequenceFlag = SequenceFlag.PRIMARY_SEQUENCE
between.ParCmd.EmitterID = 7
client.start(between)
```

### C++

```cpp
MC_SetTriggerUserFB fire;
fire.ParCmd.EmitterID = 7;
client.execute(fire);                                  // fires at once

auto& between = client.create<MC_SetTriggerUserFB>();  // fires after the motions sent before it
between.ProcessingMode = ProcessingMode::TRIGGER_BUFFERED;
between.SequenceFlag = SequenceFlag::PRIMARY_SEQUENCE;
between.ParCmd.EmitterID = 7;
client.start(between);
```

## See also

{{fb MC_ReactAtTriggerFB}} · {{fb MC_WaitForTriggerFB}} · [Triggers](Concepts-Triggers)
