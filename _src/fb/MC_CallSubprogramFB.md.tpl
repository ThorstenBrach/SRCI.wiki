## How it works

Starts a **program of the robot vendor** on the robot controller by its number (`JobID`) and
exchanges up to 190 bytes of data with it in each direction (`Data`, `OutCmd.ReturnData`). This
connects existing robot programs (e.g. a vendor's welding or palletizing routine) to SRCI.

- `ProcessingMode`:
  - `BUFFERED` / `ABORTING`: in the sequence (`SequenceFlag` primary or secondary); the subprogram may
    move the robot, and GroupStop / GroupInterrupt / GroupContinue apply to it.
  - `PARALLEL` (default): next to the motions; the subprogram must not move.
  - `CONTINUOUS`: started again after each run until `DEACTIVATE`; `Data` may change meanwhile
    (`ParameterAccepted`).
  - trigger modes with `ListenerID` > 0.
- `OutCmd.InProgress`, `Progress` (if the subprogram reports it) and `InstanceID` (to stop exactly
  this run with `MC_StopSubprogramFB`).
- The meaning of the bytes is defined by you on both sides. For 26 bytes in every cycle use
  {{fb MC_WriteCallSubprogramCyclicFB}} / {{fb MC_ReadCallSubprogramCyclicFB}}.
- While a subprogram runs in the primary sequence, jogging and ReturnToPrimary are only possible if
  allowed by `AllowSecSeqWhileSubprogram` (RobotTask configuration).

<!-- parameters -->

## Examples

<!-- st Sub -->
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

## See also

{{fb MC_WriteCallSubprogramCyclicFB}} · {{fb MC_ReadCallSubprogramCyclicFB}} · [Sequences](Concepts-Sequences)
