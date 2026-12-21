# Functions

Besides the function blocks, the library contains functions. Most of them are used inside the
library – to pack and unpack the telegram, to convert values and to write readable log entries –
but you can call them in your own program as well, for example to show an enumeration value as
text in a visualization.

- **Structured Text:** call them by name, e.g. `sText := BLENDING_MODE_TO_STRING(Value := MyMode);`.
- **Python:** the functions have the same names and live in the package `srci.functions`, sorted
  into the same folders. They are called with keyword arguments:

```python
from srci.functions.Convert.TO_STRING.ABORTING_MODE_TO_STRING import ABORTING_MODE_TO_STRING
from srci.types import AbortingMode

ABORTING_MODE_TO_STRING(Value=AbortingMode.BUFFER)   # 'BUFFER (0)'
```

- **C++:** the functions have the same names, with one header each in the same folders
  (`srci/functions/...`). Texts are returned as `STRING<n>`:

```cpp
#include "srci/functions/Convert/TO_STRING/ABORTING_MODE_TO_STRING.hpp"

int main() {
    std::printf("%s\n", ABORTING_MODE_TO_STRING(AbortingMode::BUFFER).c_str());   // BUFFER (0)
}
```

## Check

<a id="check"></a>

Compare two data sets, e.g. the tool data in the PLC with the data read from the robot.

{{functions Check}}

## Common

<a id="common"></a>

Timer helpers used by the step chains of the blocks.

{{functions Common}}

## Convert

<a id="convert"></a>

Conversions between the data types of the library and the format of the telegram, and texts of
enumeration values (`<ENUMERATION>_TO_STRING`, result like `BUFFER (0)`).

{{functions Convert}}

## String

<a id="string"></a>

{{functions String}}

## Swap

<a id="swap"></a>

Change the byte order of a value. The library uses them when `RobotLibraryParameter.SWAP_BYTE_ORDER`
is TRUE.

{{functions Swap}}
