# Elementary data types

The library uses the elementary data types of IEC 61131-3. In Python the generated types use the
following equivalents; a value must fit into the range of its IEC type.

| IEC 61131-3 | Size | Range / content | Python |
|---|---|---|---|
| `BOOL` | 1 bit (1 byte in the telegram) | FALSE, TRUE | `bool` |
| `BYTE`, `WORD`, `DWORD` | 8 / 16 / 32 bit | bit strings | `int` |
| `SINT`, `INT`, `DINT` | 8 / 16 / 32 bit | signed integers | `int` |
| `USINT`, `UINT`, `UDINT` | 8 / 16 / 32 bit | unsigned integers | `int` |
| `REAL` | 32 bit | IEEE 754 single precision | `float` |
| `LREAL` | 64 bit | IEEE 754 double precision | `float` |
| `TIME` | 32 bit | duration in ms, e.g. `T#500MS` | `int` (ms) |
| `STRING(n)` | n + 1 bytes | text of at most n characters | `str` |
| `ARRAY[a..b] OF T` | | fixed number of elements, index a..b | list-like array with the same index range |

Units used in the parameter tables: positions in mm, angles in degrees, rates in % of the
reference values of the robot, times in ms unless stated otherwise.
