## How it works

While `Enable` is TRUE, the robot runs in a **high path accuracy mode**: the TCP stays closer to the
programmed path – especially in arcs, corners and at higher speed – and the robot may reduce the
speed where it would otherwise leave the path. The block has no parameters; which
measures the robot takes is decided by the robot controller.

The figure shows the idea with a simple model: at a corner, normal planning cuts the corner, the
accurate mode slows down and stays closer to the path.

{{figure fbb_path_accuracy}}

**When to use:** processes where the path itself is the result – gluing, sealing, welding, cutting,
deburring, or measuring along a contour. For pure handling it only costs cycle time. Switch it on
for these motions and off again afterwards.

**Over time:** an Enable block in the parallel buffer. `Enabled` means the mode is active; the
robot also reports it in `AxesGroup.State.ConfigurationData.PathAccuracyMode`. Switch it on before
you send the motions that need it – whether motions already in the buffer are affected is up to the
robot controller. With `Enable` = FALSE the robot returns to its normal planning.

Other ways to influence the path: blending and lower dynamics in the motion parameters
([Motion parameters](Concepts-MotionParameters)), and the strategy at singular poses
({{fb MC_AvoidSingularityFB}}).

<!-- parameters -->

## Examples

<!-- st Accurate -->
<!-- /st -->

### Python

```python
from srci.fb import MC_PathAccuracyModeFB

acc = MC_PathAccuracyModeFB()
client.enable(acc)
# ... accurate motions, e.g. the glue path ...
client.disable(acc)
```

### C++

```cpp
auto& acc = client.create<MC_PathAccuracyModeFB>();
client.enable(acc);
// ... accurate motions, e.g. the glue path ...
client.disable(acc);
```

## See also

[Motion parameters](Concepts-MotionParameters) · {{fb MC_AvoidSingularityFB}}
