## How it works

**Measures the load step by step**: you bring the robot into four different poses yourself – by
jogging ({{fb MC_GroupJogFB}}) or with motion commands – and let the robot controller save each one.
A last step calculates mass, centre of gravity and inertia from the saved poses and returns them in
`OutCmd.LoadData` (`LoadDataAvailable` = TRUE). The block itself does not move the robot.

| `Mode` | Step |
|---|---|
| `RESET` (default) | delete the poses saved so far – start every measurement with it |
| `FIRST_POSITION` … `FOURTH_POSITION` | save the current pose |
| `LOAD_CALCULATION` | calculate from the four saved poses; result in `OutCmd.LoadData` |

Execute the block once per step with the next `Mode` (one instance, a new rising edge each time).
Store the result with {{fb MC_WriteLoadDataFB}}.

{{figure fa_load_measurement}}

The middle row is this block: `RESET`, four saved poses with your motions in between, then
`LOAD_CALCULATION`. The upper row shows the automatic measurement for comparison.

When to use it: when the robot cannot make the measuring motion of
{{fb MC_LoadMeasurementAutomaticFB}} – e.g. in a tight cell – or when you want to choose the poses
yourself.

Behaviour: by default the step is a command of the primary sequence (`ProcessingMode` `BUFFERED`,
`SequenceFlag` `PRIMARY_SEQUENCE`), so it waits until the motions before it have finished. That is
what you want: send the motion to the next pose and the save step behind it. With `PARALLEL` (and
`SequenceFlag` `NO_SEQUENCE`) it runs at once.

Points to watch:

- The robot must **stand still** when a pose is saved.
- Choose poses that differ clearly in the wrist axes; similar poses give a poor result.
- `Mass` [kg]: the expected mass, if known.
- The robot controller keeps the saved poses between the steps; a `RESET` makes sure no old pose
  from an earlier, aborted measurement is used.

<!-- parameters -->

## Examples

<!-- st LoadSeq -->
LoadSeq.ParCmd.Mode := StepMode;      // FIRST_POSITION ... LOAD_CALCULATION
<!-- done -->
NewLoad := LoadSeq.OutCmd.LoadData;
<!-- /st -->

### Python

```python
from srci.fb import MC_LoadMeasurementSequentialFB
from srci.types import LoadMeasurementSteps

def step(mode):
    blk = MC_LoadMeasurementSequentialFB()
    blk.ParCmd.Mode = mode
    return client.execute(blk, timeout=120.0)

step(LoadMeasurementSteps.RESET)
for mode in (LoadMeasurementSteps.FIRST_POSITION, LoadMeasurementSteps.SECOND_POSITION,
             LoadMeasurementSteps.THIRD_POSITION, LoadMeasurementSteps.FOURTH_POSITION):
    input(f"move the robot to pose {mode.name} and press Enter")
    step(mode)
print(step(LoadMeasurementSteps.LOAD_CALCULATION).OutCmd.LoadData)
```

### C++

```cpp
MC_LoadMeasurementSequentialFB meas;
auto step = [&](LoadMeasurementSteps mode) {
    meas.ParCmd.Mode = mode;
    client.execute(meas, 120.0);
};

step(LoadMeasurementSteps::RESET);
int pose = 1;
for (auto mode : {LoadMeasurementSteps::FIRST_POSITION, LoadMeasurementSteps::SECOND_POSITION,
                  LoadMeasurementSteps::THIRD_POSITION, LoadMeasurementSteps::FOURTH_POSITION}) {
    std::printf("move the robot to pose %d and press Enter\n", pose++);
    std::cin.get();
    step(mode);
}
step(LoadMeasurementSteps::LOAD_CALCULATION);
std::printf("mass %.2f kg\n", meas.OutCmd.LoadData.Mass);
```

## See also

{{fb MC_LoadMeasurementAutomaticFB}} · {{fb MC_WriteLoadDataFB}} · {{fb MC_GroupJogFB}}
