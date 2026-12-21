## How it works

**Hand guiding**: while `Enable` is TRUE and the robot reports `Enabled`, the robot can be pushed and
pulled by hand. Typically the robot controller compensates the weight of arm, tool and load, so the
arm follows the hand and stays where it is released. Typical uses: teaching positions quickly, moving
the robot out of a tight spot, guiding it close to a part before a fine jog.

- Only in **T1 External** with the enabling switch pressed; the speed is limited (≤ 250 mm/s).
  Leaving T1 External ends it ([Operation modes](Concepts-OperationModes)).
- `Enabled` (and `OutCmd.Enabled`) come from the robot: TRUE means hand guiding is really active.
  With `Enable` = FALSE the robot holds the position it was guided to.
- Not possible during a motion. To leave a path and come back: {{fb MC_GroupInterruptFB}} → FreeDrive
  → {{fb MC_ReturnToPrimaryFB}} → {{fb MC_GroupContinueFB}}.
- Not possible together with force control, force limit, hard-stop search, soft switch or collision
  detection – switch these off first.
- Set the correct tool and load ({{fb MC_WriteToolDataFB}}, {{fb MC_WriteLoadDataFB}}) before: with
  wrong mass data the arm may not stay where it is released.

For a robot that should yield to a part in a limited space while the program runs, use
{{fb MC_SoftSwitchTcpFB}}; for moving by buttons, {{fb MC_GroupJogFB}}. To read the guided position,
use {{fb MC_ReadActualPositionFB}}.

<!-- parameters -->

## Examples

<!-- st Free -->
<!-- /st -->

### Python

```python
from srci.fb import MC_FreeDriveFB, MC_ReadActualPositionFB

free = MC_FreeDriveFB()
client.enable(free)          # T1 External, enabling switch pressed
input("guide the robot, then press Enter")
client.disable(free)
taught = client.execute(MC_ReadActualPositionFB()).OutCmd
```

### C++

```cpp
auto& free_drive = client.create<MC_FreeDriveFB>();
client.enable(free_drive);   // T1 External, enabling switch pressed
std::printf("guide the robot, then press Enter\n");
std::cin.get();
client.disable(free_drive);
MC_ReadActualPositionFB read;
const auto taught = client.execute(read).OutCmd;
```

## See also

{{fb MC_GroupJogFB}} · {{fb MC_SoftSwitchTcpFB}} · [Operation modes](Concepts-OperationModes)
