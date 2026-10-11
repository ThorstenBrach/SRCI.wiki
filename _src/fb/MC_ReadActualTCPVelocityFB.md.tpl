## How it works

Reads the **current speed of the TCP** [mm/s] (`OutCmd.ActualTCPVelocity`), once or continuously.

- `ToolNo` / `FrameNo` choose the reference (they do not change the active tool or frame).
- `ProcessingMode` `CONTINUOUS`: new values whenever the speed changes, `Valid` stays TRUE until
  `DEACTIVATE`. Also usable as trigger action (`ListenerID`).

<!-- parameters -->

## Examples

<!-- st Speed -->
Speed.ProcessingMode := ProcessingModeEnum.PARALLEL;
Speed.ParCmd.ToolNo := 1;
<!-- done -->
TcpSpeed := Speed.OutCmd.ActualTCPVelocity;
<!-- /st -->

### Python

```python
from srci.fb import MC_ReadActualTCPVelocityFB

v = client.execute(MC_ReadActualTCPVelocityFB()).OutCmd.ActualTCPVelocity
print(f"{v:.1f} mm/s")
```

## See also

{{fb MC_ReadActualPositionFB}} · [Motion parameters](Concepts-MotionParameters)
