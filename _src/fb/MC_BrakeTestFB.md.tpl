## How it works

**Runs the brake test of the robot** for the selected axes. Typically the robot controller
closes each brake and checks with the motor that it still holds. The robot moves during the test and ends
where it started.

**When to use:** many robots with safety functions demand a brake test at fixed intervals and
limit or stop the robot when the time has run out. The robot reports this with `BrakeTestRequired`
(`AxesGroup.State.ConfigurationData.BrakeTestRequired`). Run the test in a safe moment of the cycle,
e.g. at the home position when no part is gripped. {{fb MC_OpenBrakeFB}} is the opposite case:
it opens the brakes on purpose.

**Over time:** the test is a command of the sequence like a motion: `AbortingMode` (`BUFFER` or
`ABORT`) and `SequenceFlag` (default `PRIMARY_SEQUENCE`) apply, `Active` is TRUE while it runs and
`Done` when all selected axes are tested. It can take a while – give your step chain (and the
Python and C++ `timeout`) enough time. An interrupted or aborted test (`CommandInterrupted`,
`CommandAborted`) has no valid result and must be repeated.

**Parameters and results:**

- `RobotAxesActive` (J1 … J6) and `ExternalAxesActive` (E1 … E6) select the axes. **Select them** –
  in the library no axis is selected at the start, and an empty selection tests nothing.
- When `Done`: `OutCmd.RobotAxesStatus` / `ExternalAxesStatus` per axis, TRUE = passed.
  `RobotAxesWarning` / `ExternalAxesWarning` TRUE = the robot has a warning for this axis (e.g. a
  brake close to its limit); read the messages of the robot.
- If a brake fails, the robot stops with a warning. Move it to a safe position at low speed and
  have the brake checked.

The procedure, the speed and the intervals are defined by the robot vendor – see the vendor pages
and the robot documentation.

<!-- parameters -->

## Examples

<!-- st Brake -->
Brake.ParCmd.RobotAxesActive.AxisJ1 := TRUE;
Brake.ParCmd.RobotAxesActive.AxisJ2 := TRUE;
Brake.ParCmd.RobotAxesActive.AxisJ3 := TRUE;
<!-- done -->
BrakesOk := Brake.OutCmd.RobotAxesStatus.AxisJ1 AND Brake.OutCmd.RobotAxesStatus.AxisJ2 AND Brake.OutCmd.RobotAxesStatus.AxisJ3;
<!-- /st -->

### Python

```python
from srci.fb import MC_BrakeTestFB

if client.program.axes_group.State.ConfigurationData.BrakeTestRequired:
    test = MC_BrakeTestFB()
    for j in ("AxisJ1", "AxisJ2", "AxisJ3", "AxisJ4", "AxisJ5", "AxisJ6"):
        setattr(test.ParCmd.RobotAxesActive, j, True)
    st = client.execute(test, timeout=300.0).OutCmd.RobotAxesStatus
    print("passed" if all(getattr(st, f"AxisJ{i}") for i in range(1, 7)) else "brake failed")
```

### C++

```cpp
if (client.program().axes_group.State.ConfigurationData.BrakeTestRequired) {
    MC_BrakeTestFB test;
    auto& axes = test.ParCmd.RobotAxesActive;
    axes.AxisJ1 = axes.AxisJ2 = axes.AxisJ3 = axes.AxisJ4 = axes.AxisJ5 = axes.AxisJ6 = true;
    const auto& st = client.execute(test, 300.0).OutCmd.RobotAxesStatus;
    const bool passed = st.AxisJ1 && st.AxisJ2 && st.AxisJ3 && st.AxisJ4 && st.AxisJ5 && st.AxisJ6;
    std::printf("%s\n", passed ? "passed" : "brake failed");
}
```

## See also

{{fb MC_OpenBrakeFB}} · {{fb MC_SafeReferencingFB}} · [User data](Concepts-UserData)
