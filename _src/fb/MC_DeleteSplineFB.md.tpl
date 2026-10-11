## How it works

Deletes the spline `SplineID` on the robot controller (-1 = all splines). A {{fb MC_MoveSplineFB}} that
is running this spline is aborted with an error.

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

## See also

{{fb MC_CreateSplineFB}}
