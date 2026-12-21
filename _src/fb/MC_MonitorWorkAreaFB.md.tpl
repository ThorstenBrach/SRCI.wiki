## How it works

**Reports continuously whether work area `WorkAreaNo` is active and whether it is violated**, while
`Enable` is TRUE and `Valid` is reported. The robot does the monitoring and the reaction by itself;
this block only shows the state in the PLC – e.g. for a lamp, an HMI message, or to hold the next
step of the program while the robot is outside its permitted space.

- `OutCmd.ActivationState` = 1: the work area is active ({{fb MC_ActivateWorkAreaFB}}).
- `OutCmd.MonitoringState` = 1: the robot violates it – it is outside an area with `AreaMode` FALSE,
  or inside an area with `AreaMode` TRUE.
- Both are words; the library uses bit 0 only. Compare with 0 (`<> 0`).

{{figure add_work_area_reaction}}

**Over time:** after `Enable` the block is `Busy` until the robot sends the first state; then `Valid`
is TRUE and the outputs follow the robot. A change of `WorkAreaNo` while enabled is sent again
(`ParameterAccepted`). Use one instance per work area that you want to watch. Switching the block
off only stops the reports – the work area itself stays active, and the robot still reacts to a
violation as defined by its `ReactionMode`.

With `ReactionMode` `NO_REACTION` this block is the only place where a violation becomes visible – the
robot does not stop. Work areas are **not a safety function**.

<!-- parameters -->

## Examples

<!-- st Mon -->
Mon.ParCmd.WorkAreaNo := 1;
<!-- done -->
AreaActive   := ( Mon.OutCmd.ActivationState <> 0 );
AreaViolated := ( Mon.OutCmd.MonitoringState <> 0 );
<!-- /st -->

### Python

```python
from srci.fb import MC_MonitorWorkAreaFB

mon = MC_MonitorWorkAreaFB()
mon.ParCmd.WorkAreaNo = 1
client.enable(mon)
print("active" if mon.OutCmd.ActivationState else "inactive",
      "violated" if mon.OutCmd.MonitoringState else "ok")
```

### C++

```cpp
auto& mon = client.create<MC_MonitorWorkAreaFB>();
mon.ParCmd.WorkAreaNo = 1;
client.enable(mon);
client.call([&] {
    std::printf("%s, %s\n", mon.OutCmd.ActivationState ? "active" : "inactive",
                mon.OutCmd.MonitoringState ? "violated" : "ok");
});
```

## See also

{{fb MC_ActivateWorkAreaFB}} · {{fb MC_WriteWorkAreaFB}} · {{fb MC_ReadWorkAreaFB}}
