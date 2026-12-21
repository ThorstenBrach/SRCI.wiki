# Elementary data types

The library uses the elementary data types of IEC 61131-3. In Python and C++ the generated types use
the following equivalents; a value must fit into the range of its IEC type.

| IEC 61131-3 | Size | Range / content | Python | C++ |
|---|---|---|---|---|
| `BOOL` | 1 bit (1 byte in the telegram) | FALSE, TRUE | `bool` | `bool` |
| `BYTE`, `WORD`, `DWORD` | 8 / 16 / 32 bit | bit strings | `int` | `std::uint8_t`, `uint16_t`, `uint32_t` |
| `SINT`, `INT`, `DINT` | 8 / 16 / 32 bit | signed integers | `int` | `std::int8_t`, `int16_t`, `int32_t` |
| `USINT`, `UINT`, `UDINT` | 8 / 16 / 32 bit | unsigned integers | `int` | `std::uint8_t`, `uint16_t`, `uint32_t` |
| `REAL` | 32 bit | IEEE 754 single precision | `float` | `float` |
| `LREAL` | 64 bit | IEEE 754 double precision | `float` | `double` |
| `TIME` | 32 bit | duration in ms, e.g. `T#500MS` | `int` (ms) | `std::uint32_t` (ms) |
| `STRING(n)` | n + 1 bytes | text of at most n characters | `str` | `STRING<n>`, text with `c_str()` |
| `ARRAY[a..b] OF T` | | fixed number of elements, index a..b | list-like array with the same index range | `ARRAY<a, b, T>` with the same index range |

In C++ the IEC names are available as well, e.g. `srci::REAL` or `srci::DINT`. Python reports a value
outside the range with an error; in C++ the compiler converts it like any other assignment, so
compile with warnings.

Units used in the parameter tables: positions in mm, angles in degrees, rates in % of the
reference values of the robot, times in ms unless stated otherwise.
