## How it works

**Measures the load step by step**: move the robot (e.g. with {{fb MC_GroupJogFB}}) to four
different poses and save each one, then let the robot calculate.

| `Mode` | Step |
|---|---|
| `RESET` (default) | delete the saved poses |
| `FIRST_POSITION` … `FOURTH_POSITION` | save the current pose |
| `LOAD_CALCULATION` | calculate; result in `OutCmd.LoadData` |

- The robot must stand still for each step. Four different poses are needed for the calculation.
- `Mass` [kg]: expected mass, if known.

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

## See also

{{fb MC_LoadMeasurementAutomaticFB}} · {{fb MC_WriteLoadDataFB}}
