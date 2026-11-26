# splent_feature_lab_vscode

The `lab_vscode` feature of a [SPLENT](https://splent.io) product line: a lab
session (splent_feature_lab_sessions) opened in its owner's desktop VS Code.

On the session page, in lab_sessions' «From your computer», its owner
finds:

- **Open in VS Code**: the machine's agent runs VS Code's tunnel in the lab,
  as them. The page shows a code to enter at github.com/login/device; once
  they sign in, their VS Code (Remote - Tunnels extension) or vscode.dev
  connects to the lab: files, terminal, debugger and extensions, with the
  GPU. «Close VS Code», the end of the session, or turning
  `LAB_VSCODE_TUNNELS` off stops it and takes it off their GitHub account.
- **Only notebooks**: the steps for VS Code's Jupyter extension, which runs
  the notebooks on their computer in the session through lab_sessions'
  address (it goes through the portal's gateway).

The tunnel does not go through the portal's gateway: it goes through
Microsoft's tunnel service, and needs a GitHub account.

## Use it in a product

```bash
splent feature:add splent_feature_lab_vscode
```

It needs lab_sessions (it uses its `register_lab_helper` and its slot
`lab_sessions.session.connect`), reservations and auth. Then, on every
machine that runs sessions, install the helper `agent/vscode.py` beside
lab_sessions' agent (1.19.0 or later): see `agent/README.md`.

`LAB_VSCODE_TUNNELS` (a runtime setting, on by default) lets an
administrator turn tunnels off from the settings panel; the notebook steps
stay.

## Develop

```bash
splent feature:test splent_feature_lab_vscode
```

## Release

```bash
splent feature:release splent_feature_lab_vscode
```
