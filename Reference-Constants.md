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

<table>
<tr><th width="260">Name</th><th width="150">Type</th><th width="150">Value</th><th width="202">Description</th></tr>
<tr><td><b>TOOL_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>20</code></td><td>Maximal amount of tools SRCI_PLC_TEST: 20 like the SDK simulator (was the parameter of the library reference)</td></tr>
<tr><td><b>FRAME_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>20</code></td><td>Maximal amount of frames SRCI_PLC_TEST: 20 like the SDK simulator (was the parameter of the library reference)</td></tr>
<tr><td><b>LOAD_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>20</code></td><td>Maximal amount of loads SRCI_PLC_TEST: 20 like the SDK simulator (was the parameter of the library reference)</td></tr>
<tr><td><b>WORK_AREAS_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>16</code></td><td>Maximal amount of work areas</td></tr>
<tr><td><b>SYSTEM_LOG_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>32</code></td><td>Maximal amount of system logs</td></tr>
<tr><td><b>MESSAGE_LOG_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>100</code></td><td>Maximal amount of message logs</td></tr>
<tr><td><b>MESSAGE_TEXT_LEN</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>255</code></td><td>Maximum string length for message texts</td></tr>
<tr><td><b>LIST_ENTRIES_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>100</code></td><td>Maximal amount of List entries</td></tr>
<tr><td><b>PARAMETER_PAYLOAD_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>255</code></td><td>Maximal amount of bytes for the parameter payload</td></tr>
<tr><td><b>RESPONSE_PAYLOAD_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>255</code></td><td>Maximal amount of bytes for the response payload</td></tr>
<tr><td><b>SUB_PROGRAM_DATA_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>189</code></td><td>Maximal amount of bytes that can be exchanged with the sub program on the RC</td></tr>
<tr><td><b>SPLINE_DATA_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>64</code></td><td>Maximal amount of spline data</td></tr>
<tr><td><b>ACTIVE_CMD_REGISTER_ENTRIES_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>50</code></td><td>Maximal amount of entries in the Active Command Register</td></tr>
<tr><td><b>MESSAGE_CODES_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>15</code></td><td>Maximal amount of message codes</td></tr>
<tr><td><b>FRAGMENT_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>31</code></td><td>Maximal amount of fragments</td></tr>
<tr><td><b>SWAP_BYTE_ORDER</b></td><td><a href="Reference-ElementaryDataTypes">BOOL</a></td><td><code>TRUE</code></td><td>Flag to indicate that the byte order must be changed</td></tr>
<tr><td><b>INVALID_FRAMES_CHECK_TIMEOUT</b></td><td><a href="Reference-ElementaryDataTypes">TIME</a></td><td><code>TIME#1m0s0ms</code></td><td>Timeout for checking for invalid frames</td></tr>
<tr><td><b>ACR_USAGE_WARNING_LIMIT</b></td><td><a href="Reference-ElementaryDataTypes">REAL</a></td><td><code>80.0</code></td><td>Warning limit for ACR registers running low</td></tr>
<tr><td><b>LOG_LINE_LEN</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>1023</code></td><td>maximal length of a log line of ReadServerLog / ReadClientLog (element of LogFile)</td></tr>
</table>

## Constants

<a id="constants"></a>

`RobotLibraryConstants` holds fixed values: the SRCI version that the library implements, its own
version, the return values of the internal functions and a few limits. They cannot be changed.

<table>
<tr><th width="260">Name</th><th width="150">Type</th><th width="150">Value</th><th width="202">Description</th></tr>
<tr><td><b>SRCIVersion</b></td><td><a href="Structures-VersionStruct">VersionStruct</a></td><td><code>(MajorVersion := 1, MinorVersion := 5, PatchVersion := 0)</code></td><td>Version of SRCI specification Bit 0-4 : Minor version = Features (0..31) Bit 5-7 : Major version = Breaking change (0..07)</td></tr>
<tr><td><b>PLCLibraryVersion</b></td><td><a href="Structures-VersionStruct">VersionStruct</a></td><td><code>(MajorVersion := 1, MinorVersion := 5, PatchVersion := 8)</code></td><td>Version of the PLC library</td></tr>
<tr><td><b>AXES_GROUP_ID_MIN</b></td><td><a href="Reference-ElementaryDataTypes">BYTE</a></td><td><code>0</code></td><td>Minimal axes group ID</td></tr>
<tr><td><b>AXES_GROUP_ID_MAX</b></td><td><a href="Reference-ElementaryDataTypes">BYTE</a></td><td><code>15</code></td><td>Maximal axes groups ID</td></tr>
<tr><td><b>OK</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>0</code></td><td>OK = 0</td></tr>
<tr><td><b>RUNNING</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>1</code></td><td>Running = 1</td></tr>
<tr><td><b>HAS_ERROR</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>-1</code></td><td>HasError = -1</td></tr>
<tr><td><b>XNULL</b></td><td><a href="Reference-ElementaryDataTypes">DWORD</a></td><td><code>0</code></td><td>Null pointer</td></tr>
<tr><td><b>NULL_POINTER</b></td><td>POINTER TO <a href="Reference-ElementaryDataTypes">BYTE</a></td><td><code>0</code></td><td>Null pointer</td></tr>
<tr><td><b>REAL_CONVERSION_FACTOR</b></td><td><a href="Reference-ElementaryDataTypes">REAL</a></td><td><code>100</code></td><td>Real conversion factor ( REAL * 100 -&gt; TO_INT )</td></tr>
<tr><td><b>ACTIVE_CMD</b></td><td><a href="Reference-ElementaryDataTypes">UDINT</a></td><td><code>1</code></td><td>Active command</td></tr>
<tr><td><b>BUFFER_CMD</b></td><td><a href="Reference-ElementaryDataTypes">UDINT</a></td><td><code>2</code></td><td>Buffered command</td></tr>
<tr><td><b>MAX_ADD_TEXT_LENGTH</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>40</code></td><td>Maximal length of additional text</td></tr>
<tr><td><b>SERVER_LOG_CONTENT_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>179</code></td><td>characters of a log line per ReadServerLog response (SRCI SDK 1.1: 179; spec table 6-124: 187)</td></tr>
<tr><td><b>CYCLIC_SUB_PROGRAM_DATA_MAX</b></td><td><a href="Reference-ElementaryDataTypes">DINT</a></td><td><code>25</code></td><td>Upper index of the cyclic sub program data: 26 bytes (spec table 5-88, 6-711) one constant for all arrays of the cyclic sub program data</td></tr>
</table>

## Defines

<a id="defines"></a>

<table>
<tr><th width="260">Name</th><th width="150">Type</th><th width="150">Value</th><th width="202">Description</th></tr>
<tr><td><b>MaxTypeNameLength</b></td><td><a href="Reference-ElementaryDataTypes">INT</a></td><td></td><td>Maximal length of type name</td></tr>
</table>
