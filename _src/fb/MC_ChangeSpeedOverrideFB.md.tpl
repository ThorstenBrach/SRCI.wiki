## How it works

ChangeSpeedOverride sets the **speed override** of the robot: one percentage that scales the speed
of all programmed motions, like the override knob of a teach pendant. 100 % runs the motions as
programmed, 50 % at half speed, 0 % holds the robot on its path without ending the motion.

{{figure bm_speed_override}}

**When to use it:** a slow first run of a new program, a "reduce speed" button on the HMI, or a
slower speed while an operator is near the cell (on top of the safety functions, never instead of
them). To pause a sequence in a defined way use {{fb MC_GroupInterruptFB}}, to end it
{{fb MC_GroupStopFB}}. Jogging is not affected: {{fb MC_GroupJogFB}} has its own `Override`.

**Behavior over time:**

- The block runs in parallel to the motions: it is not put into the motion buffer and does not
  wait for a motion to end. `Done` means that the robot controller has taken over the new value.
- It acts on the running motion. As the animation shows, the robot brakes or accelerates on its
  path; the path and the target stay the same, only the time changes. If the robot controller
  cannot change a running motion, the new value applies from the next motion (check the robot
  documentation).
- The override in force is reported in every cycle in `AxesGroup.Cyclic.RobToPlc.Override`. Use
  this value for displays, not the last value you sent: the robot controller can lower it by
  itself, e.g. in the manual operation modes (in T1 the TCP speed is limited to 250 mm/s anyway).
  It reports such a reduction as information, not as an error.

**Parameter:** `Override` [%] from 0 to 100. Other values (and NaN) are refused by the block with
an error before anything is sent.

> [!NOTE]
> The start value of `ParCmd.Override` is **10 %**, the default of the specification (up to library
> 1.5.5.0 it was 5 %). Set the value explicitly anyway, and do not rely on the override the robot
> uses after start-up either: set the value you want once the RobotTask is initialized.

<!-- parameters -->

## Examples

<!-- st Override -->
Override.ParCmd.Override := 50.0;      // 50 %
<!-- /st -->

### Python

```python
from srci.fb import MC_ChangeSpeedOverrideFB

override = MC_ChangeSpeedOverrideFB()
override.ParCmd.Override = 50.0
client.execute(override)
```

### C++

```cpp
MC_ChangeSpeedOverrideFB speed;
speed.ParCmd.Override = 50;
client.execute(speed);
```

## See also

[Motion parameters](Concepts-MotionParameters#speed-override) · {{fb MC_GroupJogFB}} · {{fb MC_GroupInterruptFB}}
