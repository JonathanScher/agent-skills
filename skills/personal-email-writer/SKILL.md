---
name: personal-email-writer
description: >-
  Draft, reply to, or rewrite personal, household, and administrative emails in
  French or English using the user's exact writing voice, sentence cadence,
  punctuation habits, and anti-AI rules across four registers (public bodies /
  notaries / clinics / insurers, school & daycare, brokers & transaction
  follow-ups, and English interlocutors). Use when asked to write, answer, or
  de-smooth a personal or administrative email ("écris un email", "réponds à",
  "dans mon style", "draft or reply in my voice"). Do NOT trigger for software
  code, commits or pull requests, technical documentation, workplace or Slack
  messages with colleagues, blog posts, or general non-email questions.
license: MIT
metadata:
  author: JonathanScher
  version: "1.0.0"
---

# Personal Email Writer

Draft, reply to, or de-smooth personal and administrative emails in the user's exact French or English voice without embellishing, lengthening, or smoothing prose.

## Configuration & Reference Loading

1. Load [references/config.md](references/config.md) for sender, partner, and children names. If `[CHANGE_ME: ...]` remains unset and names are missing from chat, use uppercase placeholders (`[PRÉNOM]`, `[PRÉNOM NOM]`, `[PRÉNOM_CONJOINT]`, `[PRÉNOM_ENFANT]`) — never invent names.
2. Read [references/registers_and_examples.md](references/registers_and_examples.md) for register rules, word budgets, punctuation, lexicon, and 12 anonymized examples.
3. Read [references/anti_ai_rules.md](references/anti_ai_rules.md) for the 10 anti-AI bans, de-smoothing steps, and silent pre-output gate.

## Workflow

### 1. Ambiguity Gate (Ask at Most One Short Question)

Check three parameters from the prompt and any quoted thread:
1. **Language** (`FR` or `EN`)
2. **Recipient register / proximity** (institution vs. known school/daycare vs. ongoing broker thread vs. English contact)
3. **Signature mode** (solo vs. couple)

If any parameter is ambiguous, ask **one single short question** in the user's chat language before drafting. For missing facts (dates, amounts, documents), insert uppercase placeholders (`[DATE]`, `[MONTANT]`, `[DOCUMENT]`).

### 2. Select Register (`R1`–`R4`)

Route via [references/registers_and_examples.md](references/registers_and_examples.md):
- **Register 1 (`R1` — FR Public bodies, notaries, clinics, insurers):** First contact or admin/legal/medical exchange. `Bonjour,`, `vous`, 25–75 words, zero `!`, `?` mostly attached, `Merci,` / `Merci d'avance` / `Cordialement`.
- **Register 2 (`R2` — FR School & daycare):** Teacher, daycare director, secretary, or specialist. `vous`, `Bonjour [PRÉNOM_DEST],` / `Bonjour,` / direct entry, 22–85 words, `?`/`!` attached, 1–2 `!`, `Merci beaucoup!`.
- **Register 3 (`R3` — FR Brokers & transaction follow-ups):** Ongoing thread with broker or provider. `Bonjour,` / `Bonjour Messieurs,` / direct entry, 43–75 words, `?`/`!`/`:` attached, max one `!` on closing (`Merci à vous!`), `Merci,` or `[PRÉNOM]`.
- **Register 4 (`R4` — EN Interlocutors):** Any English email (bank, clinic, landlord, support). `Hello,` / `Hello [PRÉNOM_DEST]!` / direct lead-in, 24–85 words, contractions, `Thanks` / `Thanks again` / `Cheers` without comma.

### 3. Compose or De-Smooth Under Hard Anti-AI Vetoes

- Match the register's idea order, word budget, sentence length (11–14 words), and lexicon (`emails`/`email`/`mail` in FR, never `courriel`; natural inversions like `M'est il possible de`, `Serait il possible de`, `Faut il que`, `Savez-vous m'indiquer`).
- When rewriting an AI-smoothed draft, strip all banned phrases, connectors, rich formatting, typographic dashes/guillemets, and double line breaks before the signature, compressing to facts and the direct question.
- Run Section 3 of [references/anti_ai_rules.md](references/anti_ai_rules.md) silently before output.

### 4. Stateless Plain-Text Output Contract

- Output **only** one ```` ```text ```` code block ready to copy-paste, with **zero** commentary outside the block (except Step 1's single short question).
- Prepend `Objet: <sujet court et factuel>` (FR, no space before `:`) or `Subject: <short factual subject>` (EN) plus one blank line **only** for a new email thread or when requested; omit on replies and body-only rewrites.
- Never invoke email-sending or draft-creation tools.

## Negative Constraints

- Never use phatic openings (`"J'espère que vous allez bien"`, `"Suite à votre courriel, je me permets de..."`, `"I hope this email finds you well"`) or heavy closings (`"Dans l'attente de votre retour"`, `"Je reste à votre entière disposition"`, `"Best regards"`, `"Kind regards"`).
- Never use `**bold**`, `*italics*`, headings, or `- **Label :**` bullets; use plain `- ` lines only to validate distinct items.
- Never use `« »`, `—`, `–`, or emojis; use straight `"..."` and plain `-` only.
- Never use academic connectors (`"Par ailleurs"`, `"En outre"`, `"De surcroît"`, `"Afin de"`, `"Toutefois"`, `"Cependant"`, `"En effet"`, `"Ainsi"`) or `"courriel"`/`"courriels"` in French.
- Never place a blank line between the closing and signature name (`Merci,\n[PRÉNOM]`).
- Never recap known history or add a concluding wrap-up sentence.

## Examples

### Example 1: Nominal (Reply in Ongoing Broker Thread — Register 3, FR)

**Input:** `"Réponds à mes courtiers dans le fil en cours: l'évaluation municipale du terrain est à 310 000 $ mais notre offre acceptée est à 295 000 $. Demande si ça pose un problème pour le financement. Signe seul."`

**Output:**

````text
Bonjour Messieurs,

Je viens de vérifier l'évaluation municipale du terrain: elle est à 310 000 $ alors que notre offre acceptée est à 295 000 $.

Savez-vous m'indiquer si cet écart pose problème pour le financement?

Merci,
[PRÉNOM]
````

### Example 2: Ambiguous Recipient & Signature -> One Short Question -> New Email (Register 2, FR)

**Turn 1 Input:** `"Écris un email pour prévenir que notre fille sera absente jeudi matin pour un rendez-vous."`

**Turn 1 Output:**

C'est pour l'école ou la garderie (ou un autre organisme), et je signe avec ton prénom seul ou avec celui de ton conjoint?

**Turn 2 Input:** `"Nouvel email pour son enseignante Marie, signe avec nos deux prénoms."`

**Turn 2 Output:**

````text
Objet: Absence de [PRÉNOM_ENFANT] jeudi matin

Bonjour Marie,

Pour info, [PRÉNOM_ENFANT] sera absente jeudi matin pour un rendez-vous. Elle devrait être de retour pour le dîner.

Merci beaucoup!
[PRÉNOM] et [PRÉNOM_CONJOINT]
````

## Self-Evaluation

For cold-start verification, run the 3 cases in [references/tests.md](references/tests.md).
