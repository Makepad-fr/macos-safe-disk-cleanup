from pathlib import Path
import unittest

from check_ci_policy import check

WORKFLOW = (Path(__file__).resolve().parents[1] / 'workflows/validate.yml').read_text()


class PolicyTests(unittest.TestCase):
    def test_current_workflow(self):
        check(WORKFLOW)

    def test_privileged_trigger_is_rejected(self):
        with self.assertRaises(ValueError):
            check(WORKFLOW.replace('pull_request:', 'pull_request_target:'))

    def test_non_hosted_routes_are_rejected(self):
        for route in ('[self-hosted, Linux]', 'makepad-sandbox',
                      '{group: Default, labels: [self-hosted]}', '${{ inputs.runner }}'):
            candidate = WORKFLOW.replace('runs-on: ubuntu-latest', 'runs-on: ' + route)
            self.assertNotEqual(candidate, WORKFLOW)
            with self.subTest(route=route), self.assertRaises(ValueError):
                check(candidate)

    def test_write_token_is_rejected(self):
        with self.assertRaises(ValueError):
            check(WORKFLOW.replace('contents: read', 'contents: write'))

    def test_floating_action_is_rejected(self):
        with self.assertRaises(ValueError):
            check(WORKFLOW.replace('11d5960a326750d5838078e36cf38b85af677262', 'v4'))

    def test_persisted_credentials_are_rejected(self):
        with self.assertRaises(ValueError):
            check(WORKFLOW.replace('persist-credentials: false', 'persist-credentials: true'))

    def test_secrets_are_rejected(self):
        with self.assertRaises(ValueError):
            check(WORKFLOW + '\nenv:\n  TOKEN: ${{ secrets.DEPLOY_TOKEN }}\n')

    def test_skipped_package_check_is_rejected(self):
        with self.assertRaises(ValueError):
            check(WORKFLOW.replace('  package:\n', "  package:\n    if: github.event_name == 'push'\n"))


if __name__ == '__main__':
    unittest.main()
