"""Price list logic shared with the WhatsApp bot.

These three modules are the same code as in whatsapp-price-bot (matching,
import and reply text), kept in step by hand so each repository still clones
and runs on its own with no cross-repository dependency.
"""

from . import intents, matcher, pricing  # noqa: F401
