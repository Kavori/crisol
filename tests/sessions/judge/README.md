# Session tests

These scripts ran tests 2 and 3 of Crisol 1.0.0, and the driver also ran the trial. [What was tested](../../../docs/what-was-tested.md) has the results.
You do not need them to use Crisol, and the unit tests do not call them.

## What the scripts need

- macOS, git, and Python 3 at `/usr/bin/python3`. The scripts were not run on another system.
- Claude Code. `CRISOL_CLAUDE_BIN` names the program. Without it, the driver takes `claude` from `PATH`.
- `CRISOL_BUILD_DIR`: an empty folder outside every repository. The driver writes the throwaway repositories and the transcripts there.
- A test home at `$CRISOL_BUILD_DIR/homes/claude`, signed in to Claude Code. The driver sets `HOME` to this folder and `CLAUDE_CONFIG_DIR` to its folder `.claude`.

Each session uses your Claude account and its limits. `drive.py` sets the model and the effort.

## Risks

`approve_mcp.py` answers the permission prompts. It is a text filter and not a sandbox:

- It denies a shell command only when the text matches a short list of words and absolute paths. Another form of the same command can pass, for example a relative path out of the repository or `git -C . push`.
- It allows the agent to read every file that your user can read.
- It denies an edit outside the folder that it guards. With `adopt`, this is the whole parent folder of the repository, so put the repository alone in an empty folder.

Run the scripts only on a machine and with an account that you accept for this test.

## Limits

- The files in `variants/` hold the text of the entry file on the date of test 3. The entry file changed after that test, so the driver stops with "is not in the entry file once" for a session without a rule. To repeat test 3, first copy the present text of each rule into its file.
- No script scores a session. Read the transcript and the files in `.crisol/`.
- To score the discussion test, use [`test2-keys.md`](test2-keys.md).
