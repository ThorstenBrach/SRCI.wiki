## How it works

**Stops subprograms that were started with {{fb MC_CallSubprogramFB}}.** A motion of the subprogram
stops on its path; the CallSubprogram block of the stopped run reports `CommandAborted` and delivers
no `ReturnData`. Use it when a robot program must be ended early – e.g. a palletizing routine at the
end of a shift, or a subprogram that waits for a condition that will not come.

Which runs are stopped – `ParCmd.StopMode` and `ParCmd.TargetID`:

| `StopMode` | `TargetID` | Stops |
|---|---|---|
| `STOP_JOB_ID` (default) | the `JobID` | all runs of this program |
| `STOP_INSTANCE_ID` | `OutCmd.InstanceID` of the CallSubprogram block | exactly this run |
| `STOP_ALL_SUBPROGRAMS` | not used (leave -1) | every running subprogram |

`TargetID` starts with -1 (invalid) – set it for the first two modes. `STOP_INSTANCE_ID` is the safe
choice when the same program may run more than once at the same time.

The figure compares the three modes on the same three running subprograms:

{{figure fbb_stop_subprogram}}

**When it acts** – `ProcessingMode`: `PARALLEL` (default) at once; `BUFFERED` / `ABORTING` in the
sequence (then set `SequenceFlag` to the primary or secondary sequence – with `NO_SEQUENCE` the block
reports an error); `TRIGGER_ONCE` / `TRIGGER_MULTIPLE` when a trigger fires `ParCmd.ListenerID`.
`ParCmd.EmitterID` lets the stop itself start other actions ([Triggers](Concepts-Triggers)).

A subprogram started with `ProcessingMode` `CONTINUOUS` can also be ended by sending its
CallSubprogram block again with `DEACTIVATE` ([Function block behavior](Concepts-FunctionBlockBehavior)).

<!-- parameters -->

## Examples

<!-- st StopSub -->
StopSub.ParCmd.StopMode := StopMode.STOP_INSTANCE_ID;
StopSub.ParCmd.TargetID := Sub.OutCmd.InstanceID;    // exactly this run
<!-- /st -->

### Python

```python
from srci.fb import MC_StopSubprogramFB
from srci.types import StopMode

stop = MC_StopSubprogramFB()
stop.ParCmd.StopMode, stop.ParCmd.TargetID = StopMode.STOP_JOB_ID, 12    # all runs of JobID 12
client.execute(stop)
```

### C++

```cpp
MC_StopSubprogramFB stop;
stop.ParCmd.StopMode = StopMode::STOP_JOB_ID;
stop.ParCmd.TargetID = 12;                    // all runs of JobID 12
client.execute(stop);
```

## See also

{{fb MC_CallSubprogramFB}} · [Sequences](Concepts-Sequences)
