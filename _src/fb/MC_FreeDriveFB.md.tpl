## How it works

**Hand guiding**: while `Enable` is TRUE (and `Enabled` is reported), the robot can be pushed and pulled
by hand.

- Only in **T1 External** with the enabling switch pressed; speed ≤ 250 mm/s. Leaving T1 External
  stops it.
- Not possible during a motion. To leave a path and come back: {{fb MC_GroupInterruptFB}} → FreeDrive
  → {{fb MC_ReturnToPrimaryFB}} → {{fb MC_GroupContinueFB}} (it runs in the secondary sequence, like
  jogging).
- Not possible together with force control, force limit, hard-stop search, soft switch or collision
  detection.

<!-- parameters -->

## Examples

<!-- st Free -->
<!-- /st -->

### Python

```python
from srci.fb import MC_FreeDriveFB

free = MC_FreeDriveFB()
client.enable(free)          # T1 External, enabling switch pressed
input("guide the robot, then press Enter")
client.disable(free)
```

## See also

{{fb MC_GroupJogFB}} · [Operation modes](Concepts-OperationModes)
