# Source of the writing skill

The file `SKILL.md` in this folder is a copy of two skills of pstack, with the edits listed below. `LICENSE` is the licence notice of the source, unchanged.

- Source: pstack, the plugin in the repository `https://github.com/cursor/plugins`, folder `pstack/`.
- Version: 0.15.51, as `pstack/plugin.json` states it.
- Commit of the source repository: `515153c48278e228906827ef27ff4b20584603b8`.
- Licence: MIT, copyright (c) 2026 Lauren Tan.
- Files copied:
  - `pstack/skills/technical-writing/SKILL.md`, the first part of the copy.
  - `pstack/skills/unslop/SKILL.md`, the second part of the copy.

To compare a later version of the source with this copy, apply the edits below to the two source files, then compare the result with `SKILL.md`.

## Edits

1. Front matter. One block replaces the two blocks of the source: `name: crisol-writing`, and a description that says when a Crisol run applies the skill. The field `disable-model-invocation: true` of both sources is removed, because the agent applies the skill during a run without the owner starting it.
2. A new heading `# Crisol writing` and two new paragraphs before the first rule: which texts of a run the skill covers and how the file is ordered, and the language rule ("Write in the language that the repository sets. A rule about an English word applies to English text only.").
3. The heading `# Technical writing` becomes `## Technical writing`, and each `##` heading of that part becomes `###`.
4. In "Voice and repo specifics", the first bullet points to the list of signs in the same file: "the **unslop** skill to every doc" becomes "the signs of machine-written text below to every text", and "That skill" becomes "That list".
5. In the same part, "swarm logs" becomes "logs".
6. In the same part, the sentence "Indent code snippets with tabs." is removed. It is a rule of the source repository.
7. The heading `# Unslop` becomes `## Signs of machine-written text`.
8. In the second part, "other skills cite" becomes "other texts cite".

Every other line is the source text, unchanged. The rule numbers of the second part keep the gaps of the source (1, 2, 4, 6 and 21 are missing).
