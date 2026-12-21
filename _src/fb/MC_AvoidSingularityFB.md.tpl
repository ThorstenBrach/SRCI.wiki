## How it works

**Chooses how the robot passes singular poses** while `Enable` is TRUE. In a singular pose two
axes of the robot line up – on a six-axis arm typically axes 4 and 6 when axis 5 is near 0° (wrist
singularity). There, a Cartesian motion would need very high speeds of single joints; without a
strategy the robot slows down strongly or stops with an error. Joint motions
({{fb MC_MoveAxesAbsoluteFB}}, {{fb MC_MoveDirectAbsoluteFB}}) are not affected – they have no
problem with singular poses.

The figure shows why: near J5 = 0 the wrist must turn J4 (and J6) by up to 180° on a short piece of
path – the closer the path passes, the faster.

{{figure fbb_wrist_singularity}}

| `Mode` | Strategy | Consequence |
|---|---|---|
| `NO_CHANGE` (default) | the orientation of the tool is kept; joints make an evasive movement | the TCP may get slower near the singularity |
| `LOCK_J4` | joint 4 is held in place; the wrist moves with the other joints | the reachable orientations are limited |
| `TOOL_ORIENTATION` | a small change of the tool orientation is allowed | the orientation deviates slightly from the programmed one |

**Over time:** an Enable block in the parallel buffer. `Enabled` means the strategy is set and
applies to the following Cartesian motions. A change of `Mode` while enabled is sent again and
confirmed with `ParameterAccepted`. With `Enable` = FALSE the robot goes back to its own behavior.
The current state is also reported in `AxesGroup.State.ConfigurationData.AvoidSingularity`.

**When to use:** paths that must pass close to a wrist singularity, e.g. a tool that moves straight
down past the robot base or turns the wrist in a horizontal plane. Choose `TOOL_ORIENTATION` only
if the process tolerates a small change of the tool angle (handling yes, gluing or welding usually
not). Often it is simpler to avoid the pose: tilt the tool a few degrees or move the path.

Not every robot supports every mode – see the vendor pages.

<!-- parameters -->

## Examples

<!-- st Sing -->
Sing.ParCmd.Mode := SingularityAvoidanceMode.TOOL_ORIENTATION;
<!-- /st -->

### Python

```python
from srci.fb import MC_AvoidSingularityFB
from srci.types import SingularityAvoidanceMode

sing = MC_AvoidSingularityFB()
sing.ParCmd.Mode = SingularityAvoidanceMode.TOOL_ORIENTATION
client.enable(sing)
# ... linear motions near the wrist singularity ...
client.disable(sing)
```

### C++

```cpp
auto& sing = client.create<MC_AvoidSingularityFB>();
sing.ParCmd.Mode = SingularityAvoidanceMode::TOOL_ORIENTATION;
client.enable(sing);
// ... linear motions near the wrist singularity ...
client.disable(sing);
```

## See also

{{fb MC_PathAccuracyModeFB}} · [Positions and coordinate systems](Concepts-PositionsAndFrames) · [Motion parameters](Concepts-MotionParameters)
