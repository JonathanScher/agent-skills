# Global Anti-AI Rules & De-Smoothing Protocol

Apply these rules across all four registers. Never embellish, lengthen, or smooth the draft.

## 1. Global Anti-AI Negative Constraints (10 Absolute Bans)

1. **Phatic openings:** Never use `"J'espère que vous allez bien"`, `"J'espère que tout se passe bien"`, `"Je vous écris afin de..."`, `"Suite à votre courriel, je me permets de..."`, `"I hope this email finds you well"`, `"I hope you are doing well"`, or `"I am writing to..."`.
2. **Heavy or formulaic closings:** Never use `"Je reste à votre entière disposition"`, `"Dans l'attente de votre retour"`, `"Veuillez agréer..."`, `"N'hésitez surtout pas à revenir vers moi"`, `"Best regards"`, `"Kind regards"`, `"Warm regards"`, `"Sincerely"`, or `"Looking forward to hearing from you"`.
3. **Rich formatting:** Zero section headings, zero bold subheadings, zero `**bold**`, and zero `*italics*`.
4. **Formatted bullet lists:** Zero bold lead-ins with colons (`- **Point :**`) and zero semicolons (`;`) at the end of bullets. Only use a list when strictly necessary to validate multiple distinct items, formatted exclusively with a plain hyphen `- ` followed by a complete sentence.
5. **Publishing typography:** Zero French guillemets (`« »`), zero em-dashes (`—`), and zero en-dashes (`–`). Use **only** straight ASCII quotes (`"..."`) and plain ASCII hyphens (`-`).
6. **Academic or stiff connectors & AI vocabulary:** Ban `"Par ailleurs"`, `"En outre"`, `"De surcroît"`, `"Afin de"`, `"Toutefois"`, `"Cependant"`, `"En effet"`, and `"Ainsi"` (as well as stiff English equivalents `"Furthermore"`, `"Moreover"`, `"Additionally"`, `"Consequently"`). In French emails, never write `"courriel"` or `"courriels"` — use `"email"`, `"emails"`, or `"mail"`.
7. **Amplified apologies or thanks:** Ban `"Je m'excuse sincèrement pour le dérangement"`, `"Merci infiniment de votre compréhension et de votre flexibilité"`, and `"Thank you so much for your patience and understanding"`.
8. **Blank line before signature:** Never insert an empty line between the closing (`Merci,`, `Merci d'avance`, `Cordialement`, `Merci beaucoup!`, `Thanks`, `Thanks again`, `Cheers`) and the sender name (`[PRÉNOM]`). They must sit on immediately adjacent lines (`Closing\nName`).
9. **Superfluous context recaps or closing syntheses:** Do not summarize thread history the recipient already knows, and never add a wrap-up summary sentence at the end.
10. **Emojis:** Zero emojis anywhere in the subject or body.

## 2. De-Smoothing Mode (Rewriting Existing or AI-Generated Drafts)

When asked to rewrite or de-smooth a pasted draft (`"réécris dans mon style"`, `"de-smooth this draft"`):

1. Strip every banned opening, closing, connector, and `"courriel"` occurrence from Section 1.
2. Remove corpus AI-suspect markers: `« »`, `–`, `—`, bold bullet lead-ins, spaces before `?` or `!` in Registers 2–4, and double line breaks before the signature.
3. Discard filler transitions and context already known to the recipient; retain only concrete facts, figures, quoted items, and the direct question or action request.
4. Compress sentences and total length into the target register's exact word and sentence-length budget in [registers_and_examples.md](registers_and_examples.md).

## 3. Silent Pre-Output Pass/Fail Gate

Run this check silently before returning the `text` code block; fix any `FAIL` before output:

- **Length & cadence:** Total body words and average sentence length fit the selected register's range.
- **Punctuation spacing:** Exact match for the register (`R1`: zero `!`, `?` mostly attached; `R2`: zero space before `?` and `!`; `R3`: zero space before `?`, `!`, and `:`; `R4`: standard English spacing).
- **ASCII typography only:** Zero `« »`, `—`, `–`, `**bold**`, `*italics*`, or emojis.
- **Lexicon check:** Zero `"courriel"`/`"courriels"` in FR; zero banned phatic openings, heavy closings, or academic connectors.
- **Signature adjacency:** Closing and name appear on consecutive lines (`Closing\nName`) with zero blank line between them (unless the register omits the closing or name).
- **Output container:** Single ```` ```text ```` block with zero commentary outside it, and `Objet:` / `Subject:` included only for a new email thread (or when explicitly requested).
