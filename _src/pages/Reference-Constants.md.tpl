# Constants and library parameters

The library has three global variable lists. In Structured Text you use their names with the list
as prefix, e.g. `RobotLibraryParameter.TOOL_MAX`; in Python they are in `srci.types`
(`from srci.types import RobotLibraryParameter`), in C++ they are written
`RobotLibraryParameter::TOOL_MAX`.

## Library parameters

<a id="parameters"></a>

`RobotLibraryParameter` sets the size of the arrays of the library – how many tools, frames, loads
and work areas the PLC keeps, how long the message buffer is, how many entries the command
register has. The defaults fit most robots. Change them only if your robot has more objects than
the PLC can hold (the RobotTask then reports that the synchronization is not possible) or if you
need to save memory.

- **TwinCAT / CODESYS:** library parameters are set per project in the library manager
  (*Library Parameters* of the RobotLibrary). The PLC project has to be built again afterwards.
- **Python:** set them once at the start, before the first function block is created:

```python
import srci

srci.configure(TOOL_MAX=20, FRAME_MAX=20, LOAD_MAX=20)
```

`MESSAGE_TEXT_LEN` is a string length and cannot be changed in Python.

- **C++:** the parameters set the size of the data types, so they are fixed when the library is
  compiled. Set them as CMake variables with the prefix `SRCI_`, either on the command line or
  before `FetchContent_MakeAvailable`:

```cmake
set(SRCI_TOOL_MAX 20)
set(SRCI_FRAME_MAX 20)
set(SRCI_LOAD_MAX 20)
FetchContent_MakeAvailable(srci_client)
```

```bash
cmake -S . -B build -DSRCI_TOOL_MAX=20 -DSRCI_FRAME_MAX=20 -DSRCI_LOAD_MAX=20
```

  The target `srci::client` passes the values on to your program. The ready-made packages are built
  with the defaults; use the source code for other values.

{{constants RobotLibraryParameter}}

## Constants

<a id="constants"></a>

`RobotLibraryConstants` holds fixed values: the SRCI version that the library implements, its own
version, the return values of the internal functions and a few limits. They cannot be changed.

{{constants RobotLibraryConstants}}

## Defines

<a id="defines"></a>

{{constants RobotLibraryDefines}}
