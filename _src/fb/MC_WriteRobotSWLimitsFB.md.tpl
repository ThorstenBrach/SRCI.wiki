## How it works

Writes the **software limits** of the axes: for each robot joint J1 … J6 and each external axis
E1 … E6 a lower and an upper limit (`LimitValues`, in [°] for rotary and [mm] for linear axes). The
robot does not move any axis beyond these limits – a motion that would cross one is refused or
stopped. Alternatively, `ResetToFactoryDefaults` = TRUE restores the limits the robot was delivered
with.

**When to use it:** to keep the robot away from parts of the cell (a wall, a column, a cable that
must not be wound up) in joint space, or to restore the factory limits after a change. For
Cartesian areas use work areas ({{fb MC_WriteWorkAreaFB}}).

**Over time:**

- The robot checks the values; limits outside the mechanical range of an axis are refused.
- `Done` with `OutCmd.RestartRequested` TRUE: the robot accepted the limits, but they become active
  only after a restart of the robot controller ({{fb MC_RestartControllerFB}}). Until then
  {{fb MC_ReadRobotSWLimitsFB}} returns the old values.
- The command runs in parallel to the motions; it has no `ProcessingMode`.

The figure shows the limits of J1 in a top view, and why a written limit can apply only after a
restart:

{{figure fc_sw_limits}}

**Pitfalls:**

- `LimitValues` contains all 24 values, and all of them are sent. The start values are 0.0 – a
  block written with only one limit set would send 0.0 for all other limits. **Read the
  current limits first** ({{fb MC_ReadRobotSWLimitsFB}}), change only what you need and write the
  whole set back, as in the examples.
- If the software limits are synchronized by the {{fb MC_RobotTaskFB}} (`SWLimits`), change the
  PLC copy instead or keep both in step, see
  [RobotTask and initialization](Concepts-RobotTask#synchronization-of-data).

<!-- parameters -->

## Examples

<!-- st Limits -->
Limits.ParCmd.LimitValues := NewLimits;     // the complete set, read before with MC_ReadRobotSWLimitsFB
<!-- done -->
RestartNeeded := Limits.OutCmd.RestartRequested;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadRobotSWLimitsFB, MC_WriteRobotSWLimitsFB

limits = client.execute(MC_ReadRobotSWLimitsFB()).OutCmd.LimitValues
limits.J1UpperLimit = 120.0
wr = MC_WriteRobotSWLimitsFB()
wr.ParCmd.LimitValues = limits
if client.execute(wr).OutCmd.RestartRequested:
    print("restart the robot controller to apply")
```

### C++

```cpp
MC_ReadRobotSWLimitsFB rd;
SWLimits limits = client.execute(rd).OutCmd.LimitValues;
limits.J1UpperLimit = 120.0F;
MC_WriteRobotSWLimitsFB wr;
wr.ParCmd.LimitValues = limits;
if (client.execute(wr).OutCmd.RestartRequested) {
    std::printf("restart the robot controller to apply\n");
}
```

## See also

{{fb MC_ReadRobotSWLimitsFB}} · {{fb MC_RestartControllerFB}} · {{fb MC_WriteWorkAreaFB}}
