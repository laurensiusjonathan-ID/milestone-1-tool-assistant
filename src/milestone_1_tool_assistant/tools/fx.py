import httpx
from pydantic import BaseModel

# ExchangeRate-API "Open Access" endpoint (free, no API key required).
# Returns all rates for a base currency; we pick the quote from the `rates` dict.
# Docs: https://www.exchangerate-api.com/docs/free
# Attribution: data provided by https://www.exchangerate-api.com
RATE_URL = "https://open.er-api.com/v6/latest/{base}"


class FxInput(BaseModel):
    base: str
    quote: str


def run(args: dict) -> str:
    try:
        a = FxInput.model_validate(args)
        base = a.base.upper()
        quote = a.quote.upper()

        r = httpx.get(RATE_URL.format(base=base), timeout=8.0)
        r.raise_for_status()
        data = r.json()

        if data.get("result") != "success":
            err = data.get("error-type", "unknown error")
            return f"ERROR: fx lookup failed: API returned '{err}'"

        rates = data.get("rates", {})
        if quote not in rates:
            return f"ERROR: fx lookup failed: unsupported quote currency '{quote}'"

        return str(rates[quote])
    except Exception as e:
        return f"ERROR: fx lookup failed: {e}"
