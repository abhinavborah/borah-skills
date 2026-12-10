---
name: plain-writing
description: Write or edit text in simple technical English (STE style) that does not read as AI-generated. Short sentences, active voice, one idea each, no filler, every fact kept, checked by a script. Use when the user asks for simple, plain or technical English or STE, or says text "sounds like AI", and when writing READMEs, issues, pull request text, docs, error messages and messages to people. Not for pitch or marketing copy (use demo-pitch), and not an ASD-STE100 compliance check.
---

# Plain writing

The goal is text that a busy reader, or a reader in a second language, understands on the first read, and that sounds like a person who knows the subject.

## Procedure

1. Find the reader and what they must do or decide. Cut what does not help them.
2. Match the place. Read two or three texts already there (merged pull requests, sibling docs, the user's own messages) and copy their length, headings and tone. A sample from the user overrides the rules below.
3. Write or rewrite with the rules below. Rewrite a bad paragraph around its point. Do not swap words one at a time.
4. Compare with the source. Every number, name, condition, unit and limit must survive with the same meaning. Do not add a fact you cannot support. Ask for it, or leave it out.
5. Run the checker, then read the text once more yourself. The checker finds patterns, not bad writing.

```shell
python3 "${CLAUDE_SKILL_DIR}/scripts/check_text.py" <file>
```

Fix each ERROR. Read each WARN and decide. Add `--publish` for text that leaves this machine: it also finds placeholders, personal paths, email addresses and tokens. In Codex and other hosts, use the folder that holds this SKILL.md instead of `${CLAUDE_SKILL_DIR}`.

Return only the final text, unless the user asks what changed. Do not change code blocks, commands, paths, quotes or link targets.

## Rules for clear sentences

- Put one idea in a sentence. Use 20 words or fewer for an instruction and 25 or fewer for a description.
- Say who does what: "The server rejects the request", not "The request is rejected".
- Use simple tenses: "was removed", not "has been removed".
- Write steps as commands. Put the condition first: "If the build fails, read the log."
- Use one name for each thing, every time. Use the common word: "use", "start", "about".
- Use a verb for an action: "to configure", not "to perform the configuration of".
- Do not stack more than three nouns. Keep "the" and "a".
- Use a period or a comma. Do not use semicolons, em dashes or double hyphens.

## Rules against AI tells

Act on the first five each time you see one. The rest matter when several appear together.

1. No false contrast: "not just X, but Y", "it's not X, it's Y". State Y. Keep a contrast only if the reader believes X.
2. No closing line that repeats the paragraph or says why it matters.
3. No announcement before the point: "Here's the thing", "Let's dive in", "It's worth noting".
4. No answer to an objection that nobody made.
5. No inflated words: crucial, robust, seamless, comprehensive, leverage, delve, showcase, pivotal. State the fact or the measurement.
6. No automatic groups of three. List as many items as there are.
7. No "-ing" tail that adds importance: "..., ensuring reliability".
8. No stacked doubt: "may potentially". State the doubt once, with the reason.
9. No bold label on every list item, no title case headings, no emoji.
10. No text about the text: "This section describes". Start with the content.
11. No chat leftovers: "I hope this helps", "Certainly".
12. Give the reader what they lack. In a reply, do not explain again what they wrote.

Plain does not mean vague. Keep exact commands, errors, versions, counts and known limits. "I did not test this on Windows" is good writing.

## Example

Before: "This PR introduces a robust solution that not only resolves the timeout issue but also enhances overall reliability, ensuring a seamless experience."

After: "Uploads over 50 MB failed after 30 seconds. The client now sends them in 5 MB parts. A 400 MB upload passes in the new test."

The second version needs facts that the first one does not have. Get them from the code, the tests or the user.

## Sources

The rules are a selection in our own words. For more, read the [humanizer skill](https://github.com/blader/humanizer) and the [ASD-STE100 skill](https://github.com/danyuchn/asd-ste100-skill).
