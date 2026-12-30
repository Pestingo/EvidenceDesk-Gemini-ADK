"""Execute real ADK orchestration using deterministic, offline evidence tools."""
import asyncio
import argparse
import json
from pathlib import Path
from google.adk.runners import InMemoryRunner
from google.genai import types
from agents.offline_auditor.agent import build_agent
from audit_core import DEMO

async def run_trace(text):
    runner = InMemoryRunner(agent=build_agent(), app_name="evidence_lab")
    try:
        session = await runner.session_service.create_session(app_name=runner.app_name,user_id="local-demo")
        events = []
        async for event in runner.run_async(
            user_id="local-demo", session_id=session.id,
            new_message=types.Content(role="user",parts=[types.Part(text=text)])
        ):
            # Intentionally exclude internal/session identifiers and credentials.
            if event.author in ("evidence_search","critic","reviser"):
                content = "\n".join(p.text or "" for p in event.content.parts) if event.content and event.content.parts else ""
                events.append({"agent":event.author,"message":content,
                               "state_keys":sorted(event.actions.state_delta)})
        final = await runner.session_service.get_session(
            app_name=runner.app_name,user_id="local-demo",session_id=session.id)
        return {"mode":"adk_offline", "events":events,
                "findings":final.state.get("audit_findings",[]),
                "revised":final.state.get("audit_revision",""), "error":final.state.get("audit_error","")}
    finally:
        await runner.close()

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--claim",action="append",help="One field=value claim; repeat as needed")
    p.add_argument("--json",type=Path)
    a=p.parse_args()
    result=asyncio.run(run_trace("\n".join(a.claim) if a.claim else DEMO))
    for e in result["events"]:
        print(f"[{e['agent']}] {e['message']}\n")
    if a.json:
        a.json.parent.mkdir(parents=True,exist_ok=True)
        a.json.write_text(json.dumps(result,indent=2),encoding="utf-8")
    return int(bool(result["error"]))
if __name__=="__main__":
    raise SystemExit(main())
