"""Exercise the claim mailbox rendering and loading when Node is available."""

import shutil
import subprocess
import unittest
from pathlib import Path


@unittest.skipUnless(shutil.which("node"), "Node is needed for the JavaScript smoke test")
class MailboxUiTests(unittest.TestCase):
    def test_mailbox_cards_and_draft_lookup(self):
        source = (Path(__file__).resolve().parents[1] / "src/knowledgehub/web/workspace.js").read_text(encoding="utf-8")
        harness = r"""
const vm = require('vm');
const assert = require('assert');
const source = require('fs').readFileSync(0, 'utf8');
const element = {addEventListener() {}, focus() {}, scrollIntoView() {}};
const context = {
  document: {querySelector() { return element; }, addEventListener() {}},
  window: {addEventListener() {}},
  fetch() { return new Promise(() => {}); },
  matchMedia() { return {matches: true}; },
  assert, console
};
vm.runInNewContext(source + `
  (async () => {
    state.claimsLoaded = true;
    state.available = [{claim_id: 'CLM-1004', policy_number: 'POL-1', damage_type: 'collision'}];
    state.drafts = [{claim_id: 'CLM-1005', request_id: 'draft-1'}];
    const html = officer();
    assert(html.indexOf('lookup-form') < html.indexOf('Claim mailbox'));
    assert(html.includes('data-claim="CLM-1004"'));
    assert(html.includes('data-draft="CLM-1005"'));
    assert(!html.includes('available-claims'));
    state.page = 'officer';
    globalThis.fetch = async (path) => {
      if (path === '/claims/CLM-1004') return {ok: true, json: async () => ({claim_id: 'CLM-1004'})};
      if (path === '/claims/CLM-1005') return {ok: false, status: 409, json: async () => ({detail: 'Draft exists'})};
      if (path === '/claims/CLM-1005/draft') return {ok: true, json: async () => ({claim: {claim_id: 'CLM-1005'}, draft: {request_id: 'draft-1'}})};
      throw Error('Unexpected path: ' + path);
    };
    await loadClaim('clm-1004');
    assert.equal(state.claim.claim_id, 'CLM-1004');
    await loadClaim('clm-1005');
    assert.equal(state.claim.claim_id, 'CLM-1005');
    assert.equal(state.assessment.request_id, 'draft-1');
  })()
`, context).catch(error => { console.error(error); process.exitCode = 1; });
"""
        result = subprocess.run([shutil.which("node"), "-e", harness], input=source,
                                text=True, encoding="utf-8", capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
