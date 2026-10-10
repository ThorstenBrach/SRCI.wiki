## How it works

The speed override scales the speed of all motions of the robot, like the override knob of a
teach pendant: 100 % runs the motions as programmed, 50 % at half speed, 0 % holds the robot.

- It applies to all motion commands except jogging ({{fb MC_GroupJogFB}} has its own override)
  and hand guiding.
- It can be changed during a motion. If the robot controller supports it, the running motion
  slows down or speeds up at once; otherwise the new value applies from the next motion.
- After every new connection the robot starts with **5 %** – set the override you want after
  start-up.
- The current override is reported in every cycle (`AxesGroup.Cyclic.RobToPlc.Override`).

In the manual operation modes the robot limits the TCP speed (≤ 250 mm/s in T1) and may reduce the
override by itself; it reports this as information, not as an error.

<!-- parameters -->

## Examples

### Structured Text

```iecst
Override.ParCmd.Override := 50.0;      // 50 %
Override(Execute := SetOverride, AxesGroup := AxesGroup);
IF ( Override.Done OR Override.Error )
THEN
  SetOverride := FALSE;
END_IF
```

### Python

```python
from srci.fb import MC_ChangeSpeedOverrideFB

override = MC_ChangeSpeedOverrideFB()
override.ParCmd.Override = 50.0
client.execute(override)
```

## See also

[Motion parameters](Concepts-MotionParameters) · {{fb MC_GroupJogFB}}
