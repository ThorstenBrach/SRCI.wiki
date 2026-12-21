## How it works

DeleteSpline **removes a stored spline** from the robot controller: the spline `SplineID` that was
created with {{fb MC_CreateSplineFB}}, or all stored splines with `SplineID` = -1. The robot does
not move.

**When to use it:** before a spline number is used again – {{fb MC_CreateSplineFB}} refuses a
`SplineID` that already exists –, when a product change needs other paths, or at the start of a
program to begin with a clean state (`SplineID` = -1). Stored splines stay on the robot controller
until they are deleted, so remove the ones that are no longer needed.

**Parameter:** `SplineID` from -1 to 127; other values are refused by the block with an error
before anything is sent.

**Behavior:** a short command; `Done` when the robot controller has deleted the spline. A
{{fb MC_MoveSplineFB}} that is running this spline is aborted with an error, so delete a spline
only when no motion uses it. How a robot controller answers a `SplineID` that does not exist is
described in the robot documentation.

<!-- parameters -->

## Examples

<!-- st DelSpline -->
DelSpline.ParCmd.SplineID := 1;
<!-- /st -->

### Python

```python
from srci.fb import MC_DeleteSplineFB

d = MC_DeleteSplineFB()
d.ParCmd.SplineID = -1          # all
client.execute(d)
```

### C++

```cpp
MC_DeleteSplineFB del;
del.ParCmd.SplineID = -1;       // all
client.execute(del);
```

## See also

{{fb MC_CreateSplineFB}} · {{fb MC_MoveSplineFB}}
