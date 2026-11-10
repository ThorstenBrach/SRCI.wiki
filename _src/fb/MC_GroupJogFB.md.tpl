## How it works

Moves the robot by hand: while `Enable` is TRUE and a direction bit in `ParCmd.Control` is set,
the robot moves in that direction; when the bit is reset, it stops.

- `Mode` chooses what the bits mean: the axes X/Y/Z/RX/RY/RZ of the frame `FrameNo`
  (*JOG_FRAME*), the axes of the tool `ToolNo` (*JOG_TOOL*) or the joints J1..J6 (*JOG_AXES*).
- Positive and negative direction of the same axis at the same time is an error.
- `Override` (default 5 %) limits the jog speed; it is independent of {{fb MC_ChangeSpeedOverrideFB}}.
- `IncrementalTranslation` [mm] / `IncrementalRotation` [°] > 0: each rising edge of a bit moves
  one step; `OutCmd.DistanceReached` reports the end of the step. `0` = continuous.
- `OutCmd.MotionActive` is TRUE while the robot moves.
- If the robot controller aborts the jog (info `16#6C14` / `16#6C15`), the block reports
  `CommandAborted`.
- An invalid `ToolNo` while jogging ends with `Error` at once, and the robot stops.

Jogging runs in the **secondary sequence**. A running motion must be paused first – otherwise
GroupJog answers with an error. The typical pattern:

{{fb MC_GroupInterruptFB}} → GroupJog → {{fb MC_ReturnToPrimaryFB}} → {{fb MC_GroupContinueFB}}

<!-- parameters -->

## Examples

<!-- st Jog -->
Jog.ParCmd.Mode     := JogMode.JOG_FRAME;
Jog.ParCmd.Override := 10;
<!-- done -->
Jog.ParCmd.Control.X_J1_Pos := JogXPlusButton;    // moves while the button is pressed
Jog.ParCmd.Control.X_J1_Neg := JogXMinusButton;
<!-- /st -->

### Python

```python
from srci.fb import MC_GroupJogFB
from srci.types import JogMode

jog = MC_GroupJogFB()
jog.ParCmd.Mode = JogMode.JOG_TOOL
jog.ParCmd.IncrementalTranslation = 10.0      # 10 mm per step
client.enable(jog)

client.set(jog.ParCmd.Control, Z_J3_Pos=True)  # one step in +Z of the tool
client.run_until(lambda: jog.OutCmd.DistanceReached, timeout=10.0)
client.set(jog.ParCmd.Control, Z_J3_Pos=False)

client.disable(jog)
```

## Notes

- In T1 the robot limits the TCP speed to 250 mm/s anyway.

## See also

{{fb MC_ReturnToPrimaryFB}} · [Sequences](Concepts-Sequences)
