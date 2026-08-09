import anthropic
from milestone_1_tool_assistant.config import API_KEY, MODEL, BASE_URL_ANTHROPIC, BASE_URL_OPENAI
from pathlib import Path 
from milestone_1_tool_assistant.tools import TOOLS, REGISTRY

# Initialize the Anthropic client
client = anthropic.Anthropic(api_key=API_KEY, base_url=BASE_URL_ANTHROPIC)


SYSTEM = "You are a concise, friendly assistant. dont use formatting, markdown and emoji"  # yours to design
history: list[dict] = []

from pydantic import BaseModel
from datetime import datetime
    

class Transcript(BaseModel):
        saved_at: datetime
        system: str
        turns: list[dict]


# Streaming Call
total_in = total_out = 0
PRICE_IN, PRICE_OUT = 3.0, 15.0     # USD per 1M tokens — check current!
MAX_TURNS = 2       # exchanges kept; make it configurable
EXPORT_DIR = Path("export")

MAX_TOOL_CALLS = 8
 
def run_turn(msgs: list) -> str:
    calls = 0
    while True:
        resp = client.messages.create(model=MODEL, system=SYSTEM,
            max_tokens=1000, tools=TOOLS, messages=msgs)
                                                                                                                                                                
        msgs.append({"role": "assistant", "content": resp.content})  

        print(resp.content)  # debug: see the full response
        
        if resp.stop_reason != "tool_use":
            return "".join(b.text for b in resp.content
                           if b.type == "text")
        
        calls += len([b for b in resp.content
                      if b.type == "tool_use"])
        
        if calls > MAX_TOOL_CALLS:
            return "Stopped: too many tool calls."
        
        results = [{"type": "tool_result",
                    "tool_use_id": b.id,
                    "content": REGISTRY[b.name](b.input)}
                   for b in resp.content
                   if b.type == "tool_use"]
        
        msgs.append({"role": "user", "content": results})


def capped(h: list[dict]) -> list[dict]:
    return h[-MAX_TURNS * 2:]      # 1 exchange = 2 messages

while True:
    user = input("you> ").strip()
    if user in {"/quit", "exit"}: break

    if user == "/save":
        t = Transcript(saved_at=datetime.now(), system=SYSTEM, turns=history)
        path = EXPORT_DIR / f"transcript-{t.saved_at:%Y%m%d-%H%M%S}.json"
        #if path folder does not exist, create it
        path.parent.mkdir(parents=True, exist_ok=True)   # aman dari race condition     
        open(path, "w").write(t.model_dump_json(indent=2))
        print("saved", path); continue

    if user == "/reset":
        history.clear() 
        print("history cleared")
        total_in = total_out = 0
        continue       

    # command, before the API call:
    if user == "/tokens":
        cost = total_in/1e6*PRICE_IN + total_out/1e6*PRICE_OUT
        print(f"in={total_in} out={total_out} ≈ ${cost:.4f}")
        continue

    history.append({"role": "user", "content": user})
    reply = run_turn(history)
    print ("bot>", reply)



    
