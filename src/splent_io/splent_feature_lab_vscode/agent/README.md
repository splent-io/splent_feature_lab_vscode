# The machines' part of lab_vscode

`vscode.py` is a helper of lab_sessions' machine agent: the agent loads it
and runs VS Code's tunnel in a session's lab when the portal asks for it.
Install it on every machine that runs sessions, beside the agent, as root's
and written by nobody else (the agent leaves out a helper anyone else may
write):

```sh
sudo install -d -m 755 /opt/spark-sessions/helpers
sudo install -m 644 vscode.py /opt/spark-sessions/helpers/vscode.py
sudo systemctl restart spark-sessions
```

The agent reads its helpers when it starts, and needs lab_sessions' agent
1.19.0 or later. A machine without this file reports «this machine does not
have it» when an owner opens a session there in VS Code.

The lab needs to reach `code.visualstudio.com` (the command line, the first
time in each lab), `github.com` (the sign-in) and Microsoft's tunnel service
(`*.tunnels.api.visualstudio.com`, `*.devtunnels.ms`).
