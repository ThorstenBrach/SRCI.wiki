## How it works

Logs a user in to the **user administration of the robot controller**, e.g. to unlock functions that
need a certain user level.

- `Mode`: password only (`PASSWORD_ONLY`), user name and password, or level and password – the robot
  supports at least one. Fill in `Password`, and `Username` / `LevelID` as needed.
- `Done` = the user is logged in. A wrong password gives a warning of the robot, not an error;
  motions are not affected.
- Keep passwords out of the PLC source code (e.g. read them from a protected recipe).

<!-- parameters -->

## Examples

<!-- st Login -->
Login.ParCmd.Mode := LogonMode.USERNAME_AND_PASSWORD;
Login.ParCmd.Username := 'service';
Login.ParCmd.Password := ServicePassword;
<!-- /st -->

### Python

```python
from srci.fb import MC_UserLoginFB
from srci.types import LogonMode

login = MC_UserLoginFB()
login.ParCmd.Mode = LogonMode.USERNAME_AND_PASSWORD
login.ParCmd.Username, login.ParCmd.Password = "service", password
client.execute(login)
```

## See also

{{fb MC_ReadSystemVariableFB}}
