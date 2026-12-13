# Verify the real effect, not the load

## Define the effect before you test

- Write down the observable effect that proves the feature works, such as a message sent at the scheduled time or a stored value changed in the live system.

- Treat module load, command registration, and a clean start as setup checks only, and never report them as proof the feature works.

- Name the exact time, channel, record, or message that the effect must appear in before you run the test.

## Wait for the timed effect to fire

- For a scheduled or timed feature, wait for a real firing at its real time instead of simulating the trigger in code.

- Record the firing time and the message or record it produced, and keep that record beside your claim.

- Check that the dispatch name the scheduler calls matches the handler name the module defines, because a mismatch means the feature never runs even when every module loads.

- Say plainly when no real firing has been observed yet, and do not claim the feature works until one has.

## Prove the harness actually ran

- Confirm that every command, panel call, and helper your test uses exists in the live system before you trust its result.

- Treat a test run that used a nonexistent command as a test that never ran, even when it printed no error.

- Run a small harmless read with the same harness first, and stop when that read fails or returns nothing you asked for.

## Read back state after every write

- Read back the stored state after every write your test performs, and compare the read-back value with the value you intended to write.

- Treat a write as unproven until the read-back matches, and re-run the write with the correct command when the read-back is empty or unchanged.

- Keep the before value, the intended value, and the read-back value in your report so a later reader can repeat the check.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Use `muse.skill_search` to find `verification_before_completion` when you need the general rule that no completion claim stands without fresh verification evidence.

- Use `muse.skill_search` to find `probe_true_user_path` when the effect must also be driven through the exact path the user takes.
