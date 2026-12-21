## How it works

Logs a user in to the **user administration of the robot controller**. Some robots unlock functions
or parameters only for a certain user level – for example writing system parameters with
{{fb MC_WriteSystemVariableFB}} or changing safety-related settings. The robot does not move.

**What to set:**

- `ParCmd.Mode` chooses how the user is identified; the robot supports at least one of the modes:

  | `Mode` | Needed | Check in the block |
  |---|---|---|
  | `PASSWORD_ONLY` (default) | `Password` | `Password` not empty |
  | `USERNAME_AND_PASSWORD` | `Username`, `Password` | both not empty |
  | `LEVEL_ID_AND_PASSWORD` | `LevelID`, `Password` | `LevelID` 0 … 127, `Password` not empty |

- `Done` means the user is logged in. A wrong password gives a warning of the robot, not an error;
  motions are not affected.
- How long the login lasts and what each level may do is decided by the robot controller; check the
  robot documentation.

**Security:** the password is sent in plain text in the telegram. Keep it out of the PLC source code
(for example read it from a protected recipe or let the operator enter it on the HMI), and clear
`ParCmd.Password` after `Done`.

<!-- parameters -->

## Examples

<!-- st Login -->
Login.ParCmd.Mode := LogonMode.USERNAME_AND_PASSWORD;
Login.ParCmd.Username := 'service';
Login.ParCmd.Password := ServicePassword;
<!-- done -->
Login.ParCmd.Password := '';
<!-- /st -->

### Python

```python
from srci.fb import MC_UserLoginFB
from srci.types import LogonMode

login = MC_UserLoginFB()
login.ParCmd.Mode = LogonMode.USERNAME_AND_PASSWORD
login.ParCmd.Username, login.ParCmd.Password = "service", password
client.execute(login)
login.ParCmd.Password = ""
```

### C++

```cpp
MC_UserLoginFB login;
login.ParCmd.Mode = LogonMode::USERNAME_AND_PASSWORD;
login.ParCmd.Username = "service";
login.ParCmd.Password = password;
client.execute(login);
login.ParCmd.Password = "";
```

## See also

{{fb MC_ReadSystemVariableFB}} · {{fb MC_WriteSystemVariableFB}}
