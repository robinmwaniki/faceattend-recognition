# Branch and CI policy

- Push CI runs on every branch through the Recognition CI workflow's push trigger.
- Pull-request CI runs when a PR targets develop or main.
- PRs targeting develop must originate from a feature/* branch. The Feature branch policy workflow enforces this and reports a failing check for other source branch names.
- Workflow permissions remain read-only; the policy check does not check out or execute repository code.
- Feature branches should reference the issue number and a short description, for example feature/issue-18-branch-policy.
- Merge only after the Recognition CI and source-branch policy checks pass. A skipped or missing check is not a passing check.
- The main branch remains the release branch; this workflow does not deploy or promote changes.

Repository administrators should configure branch protection/rulesets to require the actual check contexts reported by GitHub, block force pushes and direct pushes, and prevent bypass of required checks.
