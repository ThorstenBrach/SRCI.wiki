## How it works

MoveSpline **runs a stored spline** as one motion: the robot moves from its current position along
the path that was stored with {{fb MC_CreateSplineFB}} under `SplineID`, without stopping at the
points in between. The spline stays stored and can be run again; {{fb MC_DeleteSplineFB}} removes
it.

{{figure bm_spline}}

**When to use it:** to run a free-form path that was prepared once – a glue bead, a seam, a
contour – any number of times. For a path that is only known while the robot moves use
{{fb MC_DynamicSplineFB}}.

**Important parameters:**

- `SplineID` (0 … 127): the stored spline. An unknown `SplineID` is answered with an error of the
  robot controller. The speed of the path comes from the rates stored with the points; the speed
  override scales it.
- `MoveTime` > 0: a fixed time for the whole motion instead of the stored speeds; the robot
  controller reports an error if it cannot keep it.
- `BlendingMode` / `BlendingParameter`: the transition into the next buffered motion at the end of
  the spline, `AbortingMode` / `SequenceFlag`: append or replace – as for every motion block
  ([Function block behavior](Concepts-FunctionBlockBehavior#several-motions-in-a-row-the-buffer)).
  Note: the start value of `BlendingParameter` is [0, 0] in this block, while the field
  documentation names 10 for the first entry (the Move blocks start with [10, 0]). Set it when you
  use a blending mode.

**Where does the motion start?** From where the robot is. If that is not the first point of the
spline, the robot controller decides how it reaches the path – move to the first point before (e.g.
with {{fb MC_MoveLinearAbsoluteFB}}) to get a defined start.

**Behavior over time:** `CommandBuffered` – `Active` – `Done`, like every motion block.
`OutCmd.ActualIndex` shows the active segment of the spline, `Progress` [%] and `RemainingDistance`
[mm] how far the motion has come. If the spline is deleted while it runs, the block ends with an
error. A new rising edge of `Execute` while the block is `Busy` is ignored (this is intended: every command gets exactly one answer).

<!-- parameters -->

## Examples

<!-- st RunSpline -->
RunSpline.ParCmd.SplineID := 1;
<!-- /st -->

### Python

```python
from srci.fb import MC_MoveSplineFB

run = MC_MoveSplineFB()
run.ParCmd.SplineID = 1
client.execute(run, timeout=120.0)
```

## See also

{{fb MC_CreateSplineFB}} · {{fb MC_DeleteSplineFB}} · {{fb MC_DynamicSplineFB}}
