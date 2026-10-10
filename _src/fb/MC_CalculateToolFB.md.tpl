## How it works

Calculates **tool data (TCP)** from taught positions – the usual way to measure a new gripper or
torch: move the tool tip to a fixed point several times in different orientations and teach each
pose.

| `Mode` | Points in `PositionsArray` | Result |
|---|---|---|
| `THREE_POINT_METHOD`, `FOUR_POINT_METHOD` | 3 / 4 poses at the same fixed point | TCP position, orientation 0 |
| `FIVE_POINT_METHOD`, `SIX_POINT_METHOD` | like 4 points, plus points along tool +X and +Z | TCP position and orientation |
| `TWO_POINT_Z_METHOD` (default) | for SCARA robots | position and Z |
| `ABC_WORLD_METHOD`, `ABC_TWO_POINT_METHOD` | 1 / 3 points | orientation only |

- All poses are given for `ToolNo` in `FrameNo`. `ExternalTCP` = TRUE for a stationary tool.
- Result in `OutCmd.ToolData`, with `TCPMaxError` / `TCPMeanError` as quality of the measurement.
  Store it with {{fb MC_WriteToolDataFB}}.
- The robot supports only some of the methods.
- A pure calculation on the robot controller; the robot does not move. It runs in parallel to the
  motions.

<!-- parameters -->

## Examples

<!-- st CalcTool -->
CalcTool.ParCmd.Mode := ToolCalculationMode.FOUR_POINT_METHOD;
CalcTool.ParCmd.PositionsArray := Taught;   // poses 0 ... 3
CalcTool.ParCmd.ToolNo := 0;
<!-- done -->
NewTool := CalcTool.OutCmd.ToolData;
<!-- /st -->

### Python

```python
from srci.fb import MC_CalculateToolFB
from srci.types import ToolCalculationMode

calc = MC_CalculateToolFB()
calc.ParCmd.Mode = ToolCalculationMode.FOUR_POINT_METHOD
for i, pose in enumerate(taught[:4]):
    calc.ParCmd.PositionsArray[i] = pose
out = client.execute(calc).OutCmd
print(out.ToolData.Z, "mm, mean error", out.TCPMeanError)
```

## See also

{{fb MC_WriteToolDataFB}} · {{fb MC_CalculateFrameFB}}
