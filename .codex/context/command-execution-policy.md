# Native Command Execution Policy

## Execution path

Execute local shell/project commands directly. Use repository-native Make
targets, checked-in scripts and the project's selected toolchains. No command
proxy or repository PreToolUse rewriting hook is required.

Inspect unfamiliar scripts before execution. Preserve the command's actual exit
status and retain enough bounded output to explain the result. A filtered or
truncated log does not replace checking the underlying process status.

## Authority and authentication

Command execution does not authorize installation, system/service changes,
repository writes, Git delivery, publication, merge, or deployment. Apply the
current user request and the owning domain policy to each action.

Retain an established service-specific authentication/environment launcher when
that service requires it. Do not discover or inject replacement credentials. Plugin/API
actions use their own documented interfaces.

## Hooks and secret handling

The repository does not install command-rewriting or Secrets-before-read hooks.
Do not edit host-global hooks, trust records, credentials, SSH keys, managed
configuration or permissions as part of this policy change. Host-global
instructions and independent CI checks retain their own authority.

Never dump inherited environments or put secrets in command arguments, output,
configuration, task plans or evidence. Missing prerequisites are reported under
the normal feasibility model, without fabricating a successful execution.
