## How it works

GroupReset **acknowledges all pending messages** of the robot: errors and warnings of the robot
arm (RA), of the SRCI interpreter (RI) and of single commands. It deletes them in the robot
controller and in the message buffer of the PLC (`AxesGroup.MessageLog`), and resets a robot that
stopped because of an error so that it can be enabled and moved again.

Typical situations:

- **After an error:** a motion ended with `Error`, the robot stopped (collision, limit, fault
  of a drive). Remove the cause, then run GroupReset, then [EnableRobot](FunctionBlocks-General-MC_EnableRobotFB) again if the
  drives were switched off.
- **At start-up:** a message from the last connection may still be pending (for example a lost
  connection). Many robot controllers refuse to enable the robot while an error is pending, so
  run GroupReset once before EnableRobot.
- **After GroupStop:** see the note below.

If nothing is pending, GroupReset does nothing and ends with `Done`. If the cause of an error is
still there, the robot controller reports the error again right after the reset.

GroupReset only acknowledges. It does not switch the drives on ({{fb MC_EnableRobotFB}}), does not
resume an interrupted motion ({{fb MC_GroupContinueFB}}) and does not empty the motion buffer
({{fb MC_GroupStopFB}}). It has no parameters and runs in parallel to the motions.

{{timing group_reset}}

The PLC's message buffer and system log (`AxesGroup.MessageLog`) are emptied at once with the rising
edge of `Execute`, also the counter `AxesGroup.State.InvalidFrames`; the errors in the robot controller
are reset when GroupReset is `Done`. The motion block that had the error keeps its
own `Error` output until its `Execute` falls - GroupReset does not touch the outputs of other
blocks.

<!-- parameters -->

## Examples

<!-- st GroupReset -->
<!-- /st -->

### Python

```python
from srci.fb import MC_EnableRobotFB, MC_GroupResetFB

client.wait_initialized(timeout=15.0)
client.execute(MC_GroupResetFB())       # acknowledge what is left from before
client.enable(MC_EnableRobotFB())       # then switch the robot on
```

### C++

```cpp
client.wait_initialized(15.0);
client.execute<MC_GroupResetFB>();                  // acknowledge what is left from before
auto& enable = client.create<MC_EnableRobotFB>();
client.enable(enable);                              // then switch the robot on
```

## Notes

- {{fb MC_GroupStopFB}} empties the buffer and needs no reset by itself. Some robot controllers
  (for example JAKA) still accept the next motion only after a GroupReset - running GroupReset
  after GroupStop does no harm.
- Messages that were reset are gone from the PLC's message buffer. If you need a history, copy
  them from `AxesGroup.MessageLog` (or let your HMI log them) before you reset.
- To read the pending messages, see {{fb MC_ReadMessagesFB}} and [Diagnostics](Concepts-Diagnostics).

## See also

{{fb MC_EnableRobotFB}} · {{fb MC_GroupStopFB}} · {{fb MC_ReadMessagesFB}} · [Diagnostics](Concepts-Diagnostics)
