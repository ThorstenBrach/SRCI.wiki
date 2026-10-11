## How it works

While `Enable` is TRUE, the robot uses the chosen strategy to pass **singular poses** (e.g. joints 4
and 6 in line):

| `Mode` | Strategy |
|---|---|
| `NO_CHANGE` (default) | keep the orientation; joints make an evasive movement, the TCP gets slower there |
| `LOCK_J4` | joint 4 is held at 0° or 180° |
| `TOOL_ORIENTATION` | a small change of the tool orientation is allowed |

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
```

## See also

[Positions and coordinate systems](Concepts-PositionsAndFrames)
