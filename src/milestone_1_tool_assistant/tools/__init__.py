from . import calculator, fx, files
 
REGISTRY = {"calculator": calculator.run,
             "get_fx_rate": fx.run,
             "read_data": files.run}
 
TOOLS = [
  {"name": "calculator",
   "description": "Evaluate an arithmetic expression exactly. "
     "Use for ANY math instead of computing yourself.",
   "input_schema": {"type": "object", "properties":
     {"expression": {"type": "string"}},
     "required": ["expression"]}},
  {"name": "get_fx_rate",
     "description": "Get the exchange rate between two currencies. "
       "Use for ANY currency conversion instead of computing yourself.",
     "input_schema": {"type": "object", "properties":
       {"base": {"type": "string"},
        "quote": {"type": "string"}},
       "required": ["base", "quote"]}},
  {"name": "read_data",
   "description": "Read a text file from disk and return its full contents. "
     "Use for ANY file reading instead of guessing file contents.",
   "input_schema": {"type": "object", "properties":
     {"path": {"type": "string"}},
     "required": ["path"]}},
]
