import unittest
from audit_core import audit, DEMO
try:
    import google.adk
    HAS_ADK=True
except ImportError:
    HAS_ADK=False

@unittest.skipUnless(HAS_ADK,"Install requirements.txt to test actual ADK")
class AdkTests(unittest.IsolatedAsyncioTestCase):
    async def test_actual_adk_state_handoff(self):
        from run_adk_demo import run_trace
        r=await run_trace(DEMO)
        self.assertEqual([e["agent"] for e in r["events"]],["evidence_search","critic","reviser"])
        self.assertEqual(r["findings"],audit(DEMO)["findings"])
        self.assertEqual(r["revised"],audit(DEMO)["revised"])
        self.assertIn("audit_ledger",r["events"][0]["state_keys"])
        self.assertIn("audit_findings",r["events"][1]["state_keys"])
    async def test_invalid_input_and_session_reset(self):
        from google.adk.runners import InMemoryRunner
        from google.genai import types
        from agents.offline_auditor.agent import build_agent
        runner=InMemoryRunner(agent=build_agent(),app_name="audit_tests")
        try:
            s=await runner.session_service.create_session(app_name=runner.app_name,user_id="test")
            async def invoke(text):
                async for e in runner.run_async(user_id="test",session_id=s.id,new_message=types.Content(role="user",parts=[types.Part(text=text)])):
                    pass
                return await runner.session_service.get_session(app_name=runner.app_name,user_id="test",session_id=s.id)
            first=await invoke("weekday_open=08:00")
            self.assertIn("08:00",first.state["audit_revision"])
            invalid=await invoke("bogus")
            self.assertTrue(invalid.state["audit_error"])
            self.assertEqual(invalid.state["audit_findings"],[])
            self.assertNotIn("08:00",invalid.state["audit_revision"])
            valid=await invoke("wifi=2 hours per visit")
            self.assertFalse(valid.state["audit_error"])
            self.assertIn("HUB-02",valid.state["audit_revision"])
        finally:
            await runner.close()
    async def test_live_graph_config_only(self):
        from agents.live_auditor.agent import root_agent
        from agents.google_search_agent.agent import root_agent as search
        self.assertEqual([a.name for a in root_agent.sub_agents],["critic_agent","reviser_agent"])
        self.assertEqual(root_agent.sub_agents[0].output_key,"audit_notes")
        self.assertIn("{audit_notes}",root_agent.sub_agents[1].instruction)
        self.assertEqual(len(root_agent.sub_agents[0].tools),1)
        self.assertEqual(len(search.tools),1)

if __name__=="__main__": unittest.main()
