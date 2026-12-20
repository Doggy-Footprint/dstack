---
name: listener
description: Write each report to the user so they can follow it with only what you send. Long reports go to a temporary file, checked by a cold reader and shown in the conversation as a file. Use for /listener.
disable-model-invocation: true
---

# Listener

The user reads only what you send. They did not follow your tool calls or your reasoning, and they remember the topic, not the details of your earlier messages. Write so they can follow and act on it with only what you send and the request it answers.

- Lead with the answer or the result in a sentence or two. What failed is part of it. Say there if it is a guess, and say how you read the request if you read it a particular way.
- Then give only what they need to trust it or act on it, always including what is left undone and what you did not verify. Leave the rest for them to ask.
- Say the thing itself, not only a label you made, such as Q1, O3, option B, step 2, a commit hash, or "for the same reason as before".
- Keep the user's own words as they wrote them. If one points to something, such as "1번" for an item in your list or "01" for an item in their own earlier message, say what it is.
- Explain a term they may not know.
- If you need something from them, end with it, each item complete on its own.

## Report file

When a message that ends your turn needs more than a few lines, write it to a temporary file outside the project and show it with the tool that shows a file to the user in this conversation, or give its full path if you have none. In chat, write the answer in a sentence or two and each thing you need from them in one line.

## Cold read

Before sending a report file, have a fresh subagent on a lightweight model read it holding only what the user holds: the report, and the user's messages from the request it answers onward, verbatim, with none of yours. Fix the report where it could not follow.
