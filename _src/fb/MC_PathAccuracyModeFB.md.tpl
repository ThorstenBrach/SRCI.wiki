## How it works

While `Enable` is TRUE, the robot runs in a **high path accuracy mode**: it may reduce the speed so
that the path deviates less from the programmed one, especially in arcs and corners. `Enabled` shows
that the mode is active. Costs cycle time.

<!-- parameters -->

## Examples

<!-- st Accurate -->
<!-- /st -->

### Python

```python
from srci.fb import MC_PathAccuracyModeFB

acc = MC_PathAccuracyModeFB()
client.enable(acc)
# ... accurate motions ...
client.disable(acc)
```

## See also

[Motion parameters](Concepts-MotionParameters)
