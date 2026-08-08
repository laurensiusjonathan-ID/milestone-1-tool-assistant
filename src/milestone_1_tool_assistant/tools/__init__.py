from . import calculator #, fx, files
 
REGISTRY = {"calculator": calculator.run}
            # "get_fx_rate": fx.run,
            # "read_data": files.run}
 
TOOLS = [
  {"name": "calculator",
   "description": "Evaluate an arithmetic expression exactly. "
     "Use for ANY math instead of computing yourself.",
   "input_schema": {"type": "object", "properties":
     {"expression": {"type": "string"}},
     "required": ["expression"]}},
  # ... fx and files defined the same way
]
