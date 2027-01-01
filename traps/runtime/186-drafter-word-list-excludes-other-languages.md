# Trap 186: speculative decoding is fast in English and code and slow in other languages, because the drafter's word list is cut short

**Found by Blackwellboy.**

**Status: measured here, raw not published.** Shares are upper limits taken from our own texts.

**Symptom.** Speculative decoding helps a lot on English and code and much less in other
languages. It looks like a weak drafter.

| Tokens the drafter could not propose | Other languages | Code | Prose |
|---|---|---|---|
| Short list (token ids below 32,736) | up to 41% | 3% | 6% |
| List chosen by real use | about 20% | 1% | 1% |

**Mechanism.** To save time the drafter scores only part of the vocabulary. The list was simply the
lowest token ids, plus a few already seen in the text. Tokenizers give low ids to
common English pieces first, so words in many other languages fall outside. A token
that is not on the list can never be proposed, so each one ends the draft.

**Stacks and builds bitten.** A Qwen4 drafter on an RTX 5090 with a custom engine. Look for a shortlist, a top-n
vocabulary or a reduced head in any drafter.

**The check.** Tokenize real text in each language you serve and count the ids outside the list:

```python
outside = sum(i not in allowed for i in ids) / len(ids)
```

You are bitten if one language is many times worse than English.

**The fix.** Build the list from token counts over the languages and code you serve, not from the
lowest ids. Report acceptance per language.

**Related.** [Trap 111](../evaluation/111-greedy-spec-decode-medians-are-a-content-lottery.md):
speculative speed depends on the text.

**Found.** 2026-12-24.

**Attribution.** Blackwellboy.
