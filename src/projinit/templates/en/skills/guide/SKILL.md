---
name: guide
description: Explains ProjInit settings and commands from the help source, shows the current settings, and runs the setup guide again. Use when the user asks how to use ProjInit or about its settings, says "show the current settings" or "show the setup guide again", or calls {{call}}guide.
---

Answer from the ProjInit help. The only source of the explanation is the text `{{projinit}} help` shows. Do not make up what is not in the text; say it is not there.

1. If called with no topic, run `{{projinit}} help` and `{{projinit}} status` and briefly show the topic list and the current state.
2. If the question fits a topic or a command, run `{{projinit}} help <topic>` and answer from that text. The topics are start, setup, workflow, materials, team, agents, upgrade, feedback, rules, memory, checks and terms. Explain unfamiliar words with `{{projinit}} help terms`.
3. If asked to show the "setup guide", run `{{projinit}} help setup` and follow its table and steps. First ask only one thing: keep all defaults or go through them, and ask only the chosen settings one at a time.
4. If asked to change a setting, change it with the command in "How to change" of that topic. Do not edit the settings file directly. Write the changed value in the event record as a `User decision` (`events` skill).
5. At the end, tell how to change it later in two ways: the command and words to say.
