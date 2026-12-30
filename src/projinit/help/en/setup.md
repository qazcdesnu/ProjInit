# Setup guide

Before the first milestone starts, the agent shows the settings and asks about them.

## When

- Done once in the first task (`M0-T1`), after the first milestone is written in the roadmap and before the first task is finished. So the chosen settings go into the first commit.
- After that, only when the user says "show the setup guide again" or calls `/guide`. A project already in use can see it with these words too.
- Whether the guide was seen is not stored.

## Settings

| Setting | Plain description | Default |
| --- | --- | --- |
| Reference material `reference/` | Where material you keep consulting during development (specs, papers, saved web pages) goes | Empty |
| Legacy project `legacy/` | Put in a project done without ProjInit and the agent starts from it | Empty |
| Local material `private/` | Where material that must not go into the repository (contracts, internal documents) goes. Never committed | Empty |
| Workflow (PR unit, question timing) | Choose whether to check each task or leave a whole milestone to the agent. | Per task, ask now |
| Team | Several agents split the work and an evaluator reviews it. It costs about twice as much. | Off |
| Feedback | Writes up problems of ProjInit itself and sends them to the ProjInit repository. Sent only when you approve. | Off |
| Supported agents | Choose which of Claude Code, Codex and Antigravity to use. You can add or remove one later. | Claude Code only |
| Upgrade | When a new ProjInit version comes out, bring the project's rules and checks up to it. | - |
| Language | The language of the documents, records and command messages. Set at init and cannot be changed later (`language` in `projinit.toml`) | The value chosen at init |

## Steps

The agent does these in order.

1. Show the table above. The columns are setting, plain description, default and current value. Read the current values from the `Current values` section at the end of this text, and the amount of material in each material folder from `<projinit> status`.
2. Ask **only one thing**: keep all defaults or go through them. If the user wants to go through them, let them pick the settings to see (more than one may be picked).
3. Ask only the picked settings, one at a time. For each, show the plain description, the values to choose from and the recommendation.
4. Apply the answers with commands. Do not edit the settings file by hand.

   | Setting | Apply |
   | --- | --- |
   | Workflow | `<projinit> workflow --pr-unit <value> --questions <value>` |
   | Team | `<projinit> team on`, then the `team-setup` skill |
   | Feedback | `<projinit> feedback --mode <value>` |
   | Supported agents | `<projinit> init --refresh-common --agent claude --agent codex` |
   | Material folders | If there is material to put in, tell which folder it goes in; once it is in, read it and add it to the list document as the material folder rules (`knowledge/procedural/MaterialRule.md`) say |
   | Upgrade | Only tell, do not ask |
   | Language | Only tell, do not ask |

5. At the end, show the chosen values and, for each setting, "to change it later" in two ways: the command and words to say. This text comes from `## How to change` in the topic of that setting.
6. Write the chosen values in the event record as one `User decision` event. If all are defaults, write "Setup guide: all defaults".

Do not defer this question in the first task, even during an autonomous run or when the question timing is `batch`. The first task is work done together with the user.

## Topics for each setting

| Setting | Topic |
| --- | --- |
| Reference material, legacy project, local material | `<projinit> help materials` |
| Workflow | `<projinit> help workflow` |
| Team | `<projinit> help team` |
| Feedback | `<projinit> help feedback` |
| Supported agents | `<projinit> help agents` |
| Upgrade | `<projinit> help upgrade` |
