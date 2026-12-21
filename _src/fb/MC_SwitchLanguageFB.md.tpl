## How it works

Switches the **language of the robot's operating panel** and of the message texts the robot sends
from now on. The robot does not move and its program is not affected.

**When to use it:** when the language of the machine HMI changes, so that the message texts in
`AxesGroup.MessageLog` (see [Diagnostics](Concepts-Diagnostics)) and on the robot panel match the
language of the operator. Run it once after the start-up and whenever the operator changes the
language.

**What to know:**

- `ParCmd.LanguageCode`: two letters as in ISO 639-1, e.g. `'en'`, `'de'`, `'fr'`. Set it – the start
  value is empty and is refused by the block.
- `OutCmd.ActualLanguageCode` confirms the language that is now active. If the robot does not offer
  the language, it answers with an error and keeps the old one.
- Messages that are already in the buffer keep their language; only new messages use the new one.
- Which languages are available depends on the robot; check the robot documentation.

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

### C++

```cpp
MC_SwitchLanguageFB lang;
lang.ParCmd.LanguageCode = "en";
std::printf("%s\n", client.execute(lang).OutCmd.ActualLanguageCode.c_str());
```

## See also

[Diagnostics](Concepts-Diagnostics) · {{fb MC_ReadMessagesFB}}
