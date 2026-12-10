# Onboarding (pre-release)

Target: Frappe version-16, Python 3.14, subject to exact Pilot/Bench validation. No ERPNext or HRMS dependency is needed for the empty scaffold; future integration PRs must declare companion versions and installation order. License decision pending owner approval.

On a disposable development bench only, administrator checks out the exact candidate revision, runs `bench --site <test-site> install-app agrims`, checks `bench --site <test-site> list-apps`, and runs `bench --site <test-site> migrate`. Record versions and SHA. Do not deploy to production. For a later upgrade, test from the first supported installed release; initial main is documentation only and not installable.

No business DocTypes or role navigation exist yet. First successful operational use must be verified with a restricted user when the first master feature is implemented. Document permissions, setup, navigation, expected result and safe recovery at that stage. If installation fails, retain logs and discard/recreate the disposable site rather than manipulating production metadata.
