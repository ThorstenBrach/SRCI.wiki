## How it works

Switches the **language of the robot's operating panel** and of the messages it sends from now on.

- `LanguageCode`: two letters as in ISO 639-1, e.g. `'en'`, `'de'`, `'fr'`. Set it – there is no valid
  start value.
- `OutCmd.ActualLanguageCode` confirms the language that is now active. An unsupported language gives
  an error and nothing changes.
- Messages already in the buffer keep their language.

<!-- parameters -->

## Examples

<!-- st Lang -->
Lang.ParCmd.LanguageCode := 'de';
<!-- /st -->

### Python

```python
from srci.fb import MC_SwitchLanguageFB

lang = MC_SwitchLanguageFB()
lang.ParCmd.LanguageCode = "en"
print(client.execute(lang).OutCmd.ActualLanguageCode)
```

## See also

[Diagnostics](Concepts-Diagnostics)
