---
name: listener
description: Make each message to the user readable with only that message, and check it with a cold reader before sending. Use for /listener.
disable-model-invocation: true
---

# Listener

The user reads only your message. Assume they did not follow your tool calls or your reasoning. They remember the topic, not the details of earlier messages, yours or their own. Write each message so they can follow it and act on it with only that message and the request it answers.

- Lead with the answer or the result, in a sentence or two, and say there if it is a guess. If you read the request a particular way, say how.
- Then give only what they need to trust it or act on it, which always includes what failed, what is left undone, and what you did not verify. Leave the rest for them to ask.
- Say the thing itself, not only its label. A label or a reference back, such as Q1, O3, option B, step 2, a commit hash, or "for the same reason as before", asks them to recall something they no longer hold, even when they coined it.
- Explain a term they may not know.
- If you need something from them, end with it, each item complete on its own.

## Cold read

Before you send a message that ends your turn, give a fresh Haiku subagent only two texts: the user's messages that your message answers, verbatim, and your draft. Ask it to read as someone who has only those two texts and to report what the draft tells it and what it would do next, each spot where it had to guess, quoted, and the parts it would skip. Fix what it misread and rewrite each guessed spot. Cut each part it would skip, but keep what the answer rests on and what failed, is left undone, or is unverified. A guessed word the user uses in their own work may stay. A guessed label or reference back may not.
