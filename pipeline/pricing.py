"""What each model costs. The only place prices are written."""
import logging
import re

# USD per 1,000,000 tokens: (input, output). Check against your Azure price sheet.
PRICES = {
    "gpt-4o": (2.50, 10.00),
    "gpt-4o-mini": (0.15, 0.60),
    "bge-small-en-v1.5": (0.0, 0.0),  # runs locally
}


def cost_usd(model: str, tokens_in: int, tokens_out: int) -> float:
    """A dated name such as gpt-4o-2024-11-20 is priced as gpt-4o. Unknown models count as 0."""
    name = re.sub(r"-\d{4}-\d{2}-\d{2}$", "", model)
    if name not in PRICES:
        logging.getLogger("docchat.pricing").warning("no price for model=%s: add it to pipeline/pricing.py", model)
        return 0.0
    price_in, price_out = PRICES[name]
    return (tokens_in * price_in + tokens_out * price_out) / 1_000_000
