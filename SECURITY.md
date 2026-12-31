# Security

## Report a vulnerability

Report a vulnerability in private, with the vulnerability reporting of GitHub:

1. Open the **Security** tab of this repository.
2. Select **Report a vulnerability**.
3. Describe the version, the steps that show the problem, and its effect.

Do not open a public issue for a vulnerability.

## Supported version

Corrections go into the latest version. This is version 1.3.0.

## What to know before you use Crisol

- The `crisol` CLI runs the test and check commands that the agent gives it, with your user rights. It has no sandbox.
- The CLI itself makes no network connection. The commands that it runs can make one. If you set `CRISOL_TELEMETRY_DIR`, it copies the working files of a run into that folder on your machine.
- The method tells the agent to start a run itself for any change it is given. After your approval of the specification, the agent pushes a branch and opens a merge request. The merge is your decision. Crisol adds no permission rule, so the limits of the agent are the ones that you set in your agent product.
- The working files in `.crisol/` hold the output of the commands. Git ignores the folder, but the output can contain private data.
