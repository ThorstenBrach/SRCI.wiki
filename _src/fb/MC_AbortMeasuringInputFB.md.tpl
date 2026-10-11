## How it works

Ends active measurements of {{fb MC_MeasuringInputFB}}: `MeasuringID` 0 = all, otherwise the one with
this ID. The aborted measuring blocks report `CommandAborted`.

<!-- parameters -->

## Examples

<!-- st AbortProbe -->
AbortProbe.ParCmd.MeasuringID := 0;          // all
<!-- /st -->

### Python

```python
from srci.fb import MC_AbortMeasuringInputFB

client.execute(MC_AbortMeasuringInputFB())       # MeasuringID 0: all
```

## See also

{{fb MC_MeasuringInputFB}}
