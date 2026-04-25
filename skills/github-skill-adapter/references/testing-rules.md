# Testing Rules

After static validation, choose one minimal real test that best represents the target skill's core capability.

Rules:

- Pick the smallest real operation that proves the skill is not just structurally valid
- Prefer one good test over many shallow tests
- The test must be directly tied to the skill's main value
- If the target skill needs login, credentials, MCP, GUI state, or a browser session, verify those prerequisites first

Good examples:

- Create one real output file for a generation skill
- Parse one real page or document for a parser
- Trigger one real browser workflow step for an automation skill
- Run one real download action for a download skill
- Read or rewrite one minimal document for a document-processing skill

If the test cannot be completed:

- state the blocker concretely
- say whether the skill is structurally installed but functionally unverified
- do not claim success
