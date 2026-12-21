## How it works

**Starts a program of the robot vendor on the robot controller** by its number (`JobID`) and
exchanges up to 190 bytes of data with it in each direction (`ParCmd.Data`, `OutCmd.ReturnData`).
This connects existing robot programs to SRCI – e.g. a welding, palletizing or measuring routine
written in the language of the robot, or a function that SRCI does not offer.

The subprogram must exist on the robot and must be prepared for the call (how a program gets a
`JobID` and reads the data depends on the robot – see the vendor pages). The meaning of the bytes
is defined by you on both sides.

**Where it runs** – `ProcessingMode` (the block refuses other modes with an error):

| `ProcessingMode` | `SequenceFlag` | Use |
|---|---|---|
| `PARALLEL` (default) | `NO_SEQUENCE` | next to the motions; the subprogram must not move the robot |
| `BUFFERED` / `ABORTING` | `PRIMARY_SEQUENCE` or `SECONDARY_SEQUENCE` | in the sequence like a motion; the subprogram may move the robot; GroupStop / GroupInterrupt / GroupContinue apply to it |
| `CONTINUOUS` | `NO_SEQUENCE` | started again after each run until you send the block with `DEACTIVATE`; `Data` may change meanwhile (`ParameterAccepted`) |
| `TRIGGER_ONCE`, `TRIGGER_CONTINUOUS`, `TRIGGER_MULTIPLE` | `NO_SEQUENCE` | started by a trigger, `ParCmd.ListenerID` > 0 ([Triggers](Concepts-Triggers)) |

**Over time:** `CommandBuffered` when the robot has the command, `ParameterAccepted` when it has
taken the data, `InProgress` while the subprogram runs. `OutCmd.Progress` [%] shows the progress if
the subprogram reports it. `OutCmd.InstanceID` is valid as soon as the command is sent – use it to
stop exactly this run with {{fb MC_StopSubprogramFB}}. When the subprogram has ended, the block
reports `Done` and `OutCmd.ReturnData` holds its result (`Valid` = TRUE).

The figure shows which data travel when, together with the cyclic data of the two companion blocks:

{{figure fbb_subprogram_data}}

**Pitfalls:**

- While a subprogram runs in the primary sequence, jogging and {{fb MC_ReturnToPrimaryFB}} are only
  possible if the RobotTask configuration allows it (`AllowSecSeqWhileSubprogram`).
  `AllowDynamicBlending` allows blending around a subprogram call in the sequence
  ([RobotTask](Concepts-RobotTask)).
- 190 bytes are for parameters and results of a call. For values that change in every cycle while
  the subprogram runs, use {{fb MC_WriteCallSubprogramCyclicFB}} / {{fb MC_ReadCallSubprogramCyclicFB}}
  (26 bytes each).

<!-- parameters -->

## Examples

<!-- st Sub -->
Sub.ProcessingMode := ProcessingMode.BUFFERED;
Sub.SequenceFlag := SequenceFlag.PRIMARY_SEQUENCE;
Sub.ParCmd.JobID := 12;
Sub.ParCmd.Data[0] := PartType;
<!-- done -->
Result := Sub.OutCmd.ReturnData[0];
<!-- /st -->

### Python

```python
from srci.fb import MC_CallSubprogramFB
from srci.types import ProcessingMode, SequenceFlag

sub = MC_CallSubprogramFB()
sub.ProcessingMode, sub.SequenceFlag = ProcessingMode.BUFFERED, SequenceFlag.PRIMARY_SEQUENCE
sub.ParCmd.JobID = 12
sub.ParCmd.Data[0] = 3              # e.g. part type
out = client.execute(sub, timeout=120.0).OutCmd
print(out.ReturnData[0])
```

### C++

```cpp
MC_CallSubprogramFB sub;
sub.ProcessingMode = ProcessingMode::BUFFERED;
sub.SequenceFlag = SequenceFlag::PRIMARY_SEQUENCE;
sub.ParCmd.JobID = 12;
sub.ParCmd.Data[0] = 3;             // e.g. part type
const auto& out = client.execute(sub, 120.0).OutCmd;
std::printf("%d\n", out.ReturnData[0]);
```

## See also

{{fb MC_StopSubprogramFB}} · {{fb MC_WriteCallSubprogramCyclicFB}} · {{fb MC_ReadCallSubprogramCyclicFB}} · [Sequences](Concepts-Sequences)
