"""Actual ADK SequentialAgent running deterministic Python steps; no Gemini API."""
from google.adk.agents import BaseAgent, SequentialAgent
from google.adk.events import Event, EventActions
from google.genai import types
from audit_core import parse_claims, load_sources, retrieve, critique, revise

def emit(name, text, state):
    return Event(author=name, content=types.Content(role="model", parts=[types.Part(text=text)]),
                 actions=EventActions(state_delta=state))

class EvidenceSearch(BaseAgent):
    async def _run_async_impl(self, ctx):
        content = ctx.user_content
        text = "\n".join(part.text or "" for part in (content.parts or [])) if content else ""
        try:
            ledger = retrieve(parse_claims(text), load_sources())
            msg = f"Found {sum(len(r['evidence']) for r in ledger)} evidence matches for {len(ledger)} claims."
            yield emit(self.name, msg, {"audit_ledger": ledger, "audit_error": "", "audit_findings": [], "audit_revision": ""})
        except ValueError as exc:
            yield emit(self.name, str(exc), {"audit_ledger": [], "audit_error": str(exc), "audit_findings": [], "audit_revision": ""})

class Critic(BaseAgent):
    async def _run_async_impl(self, ctx):
        result = critique(ctx.session.state.get("audit_ledger", []))
        msg = "\n".join(f"{f['field']}: {f['status']}" for f in result) or "No valid claims."
        yield emit(self.name, msg, {"audit_findings": result})

class Reviser(BaseAgent):
    async def _run_async_impl(self, ctx):
        error = ctx.session.state.get("audit_error")
        result = f"Unable to audit: {error}" if error else revise(ctx.session.state.get("audit_findings", []))
        yield emit(self.name, result, {"audit_revision": result})

def build_agent():
    return SequentialAgent(name="offline_auditor", description="Local fictional evidence audit",
                           sub_agents=[EvidenceSearch(name="evidence_search"), Critic(name="critic"), Reviser(name="reviser")])

root_agent = build_agent()
