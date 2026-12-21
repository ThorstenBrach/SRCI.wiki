## How it works

Calculates **tool data (the TCP)** from taught flange poses – the usual way to measure a new
gripper, torch or pointer. Move the tool tip to a fixed point several times, each time with a
different orientation, and teach the pose. The point that stays still in all poses is the TCP. The
robot does not move during the calculation, and the result is **not stored** yet: write it with
{{fb MC_WriteToolDataFB}}.

{{figure calc_tool_measurement}}

| `Mode` | Poses in `PositionsArray` | Result |
|---|---|---|
| `THREE_POINT_METHOD`, `FOUR_POINT_METHOD` | 3 / 4 poses at the same fixed point | TCP position, orientation 0 |
| `FIVE_POINT_METHOD`, `SIX_POINT_METHOD` | like 4 points, plus poses along tool +X and +Z | TCP position and orientation |
| `TWO_POINT_Z_METHOD` (default) | intended for SCARA robots | position and Z |
| `ABC_WORLD_METHOD`, `ABC_TWO_POINT_METHOD` | 1 / 3 poses | orientation only |

The poses go into `PositionsArray[0]` … `[5]` in the order of the method; unused entries stay 0.

When to use it: after mounting or changing a tool, or after a crash, to check whether the tool is
bent. To measure a user frame use {{fb MC_CalculateFrameFB}}; to measure mass and centre of gravity
use {{fb MC_LoadMeasurementAutomaticFB}}.

Behaviour: an Execute block outside the sequence; it runs in parallel to the motions and ends with
`Done` (see [Function block behavior](Concepts-FunctionBlockBehavior)).

Points to watch:

- Teach the poses with the tool `ToolNo` in frame `FrameNo` given in the block – usually tool 0
  (the flange). Teaching with an old, wrong tool gives a wrong result.
- Use orientations that differ **clearly**, tilted around different axes. Similar poses make the
  result inaccurate.
- Check the quality: `OutCmd.TCPMeanError` and `TCPMaxError` [mm] show how well the poses meet in one
  point (−1 if the robot does not report it). Teach again if they are larger than your process allows.
- `ExternalTCP` = TRUE for a **stationary tool** (the robot carries the part to a fixed tool).
- The default `TWO_POINT_Z_METHOD` is rarely the right one for a six-axis robot – set `Mode`.
- A robot supports only some methods; see the vendor pages.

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
from srci.fb import MC_CalculateToolFB, MC_WriteToolDataFB
from srci.types import ToolCalculationMode

calc = MC_CalculateToolFB()
calc.ParCmd.Mode = ToolCalculationMode.FOUR_POINT_METHOD
for i, pose in enumerate(taught[:4]):
    calc.ParCmd.PositionsArray[i] = pose
out = client.execute(calc).OutCmd
print(out.ToolData.Z, "mm, mean error", out.TCPMeanError)

wr = MC_WriteToolDataFB()
wr.ParCmd.ToolNo, wr.ParCmd.ToolData = 1, out.ToolData
client.execute(wr)
```

### C++

```cpp
MC_CalculateToolFB calc;
calc.ParCmd.Mode = ToolCalculationMode::FOUR_POINT_METHOD;
for (int i = 0; i < 4; ++i) calc.ParCmd.PositionsArray[i] = taught[i];
const auto& out = client.execute(calc).OutCmd;
std::printf("%.2f mm, mean error %.2f\n", out.ToolData.Z, out.TCPMeanError);

MC_WriteToolDataFB wr;
wr.ParCmd.ToolNo = 1;
wr.ParCmd.ToolData = out.ToolData;
client.execute(wr);
```

## See also

{{fb MC_WriteToolDataFB}} · {{fb MC_CalculateFrameFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames)
