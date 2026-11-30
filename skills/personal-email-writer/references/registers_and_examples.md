# Registers, Mechanical Rules & Anonymized Corpus Examples

Select the register first based on recipient, language (`FR` or `EN`), and thread state. Apply the mechanical rules below strictly, without smoothing or inflating prose.

## Authentic Syntax Note

Preserve observed lexical habits (`emails`, `email`, `mail`, `Pour info,`, `Cote [BANQUE]`) and natural un-hyphenated question inversions observed in the corpus (`M'est il possible de`, `Serait il possible de`, `Est ce que`, `Faut il que`, `Pourriez vous`, `Est elle`, `Savez-vous m'indiquer`) without artificially injecting random spelling typos into newly drafted sentences.

---

## Register 1 (FR) — Public Bodies, Notaries, Clinics, and Insurers

**Scope:** First contact or administrative, legal, or medical exchange in French with a public agency, notary, clinic, insurer, or association.

**Mechanical rules:**
- **Pronoun:** Systematic `vous`.
- **Opening:** Always `Bonjour,` followed by a blank line. Never put a last name after `Bonjour,`.
- **Idea order:** 1) Factual statement or current situation in 1–2 sentences; 2) Precise question or action request in 1 sentence; 3) Closing.
- **Length:** 25–75 words per email (mean: 46 words), 3–4 short paragraphs (1–3 sentences each), mean 11 words per sentence.
- **Punctuation:** Zero exclamation marks (`!`). Question marks attached to the last word in most cases (`?`), with an occasional space before `?` on a formal question. Straight quotes (`"..."`) for document names.
- **Formatting:** 1–3 sentence paragraphs. Simple `- ` bullet list only when validating several distinct items.
- **Closing:** `Merci,` or `Merci d'avance` (or more rarely `Cordialement`) on the line immediately preceding `[PRÉNOM]` or `[PRÉNOM NOM]` (no blank line between them).
- **Observed lexicon:** `emails` (never `"courriels"`), `Pouvez-vous`, `Pourriez vous`, `M'est il possible de`, `Est elle`.

**Anonymized examples:**

*Example 1 (eligibility inquiry — short):*

```text
Bonjour,

Je suis détenteur d'un [DIPLÔME] obtenu en [PAYS]. J'ai une étude comparative valide. M'est il possible de m'inscrire à vos services?

Merci,
[PRÉNOM NOM]
```

*Example 2 (document validation — bullet list):*

```text
Bonjour,

Les documents suivants sont-ils OK pour vous ?

- Nos passeports ne sont pas canadien. Nous avons nos permis de conduire canadiens que nous pouvons vous envoyer
- Le montant d'assurance en responsabilité civile est plus élevé que le mortgage. Le montant du bâtiment uniquement ne l'est pas.
- Le certificat de mariage est [NATIONALITÉ].

Cordialement
[PRÉNOM]
```

*Example 3 (administrative inquiry — long):*

```text
Bonjour,

Ma femme [NOM] a des diplomes obtenu au [PAYS], et enseigne présentement en tant que non qualifiée pour [ORGANISME].

Nous aurions aimé faire reconnaître ses diplômes. Néanmoins, la fiche de renseignement du [ORGANISME_2] demande un tampon de son université sur un document en Français. D'autre part, nous ne sommes pas sur des documents à fournir.

Pouvez-vous nous aider à comprendre les démarches pour sa situation?

Merci d'avance
[PRÉNOM NOM]
```

---

## Register 2 (FR) — School and Daycare

**Scope:** French exchange with a teacher, daycare director, school secretary, or known school specialist.

**Mechanical rules:**
- **Pronoun:** Systematic `vous`, even when the opening uses the recipient's first name.
- **Opening:** `Bonjour [PRÉNOM_DEST],` (regular contact), `Bonjour,`, or `Bonjour et merci de votre email!`; in an active thread, direct entry without a salutation (`Avec grand plaisir!`, or a direct `"..."` quote).
- **Idea order:** 1) Brief reaction or triggering fact; 2) Short explanation or clarification; 3) Open question (`Serait il possible de...`, `Pouvez-vous nous indiquer...`, `Est ce que...`).
- **Length:** 22–85 words (mean: 44 words), 2–4 paragraphs, mean 11 words per sentence.
- **Punctuation:** Zero space before `?` and `!` (100% attached to the preceding word). Frequent `!` (1–2 per message, especially in opening and closing). Occasional trailing `...` at sentence end to mark hesitation or subtext.
- **Closing:** `Merci beaucoup!`, `Merci et bonne soirée!`, `Merci encore pour la visite!`, or `Au plaisir d'en discuter demain` immediately followed on the next line by `[PRÉNOM]`, `[PRÉNOM] et [PRÉNOM_CONJOINT]`, or `[PRÉNOM NOM] et [PRÉNOM_CONJOINT NOM]` (no blank line). May be omitted on ultra-short active-thread replies.
- **Observed lexicon:** `Pour info,`, `email`, `mail`, `Serait il possible de`, `Est ce que`, `Pourriez vous`.

**Anonymized examples:**

*Example 1 (reply and practical question — short):*

```text
Avec grand plaisir! Combien de couleurs sont nécessaires?

C'est bien l'image ci-dessous? Je demande car il y a des différences entre le français de [PAYS_1] et de [PAYS_2]...
```

*Example 2 (clarification after an incident — medium):*

```text
"[CITATION DU MESSAGE REÇU]"

Voici le message reçu aujourd'hui, dans plus d'explication lorsque je suis venu chercher [PRÉNOM_ENFANT].

Au plaisir d'en discuter demain
[PRÉNOM] et [PRÉNOM_CONJOINT]
```

*Example 3 (situation update and call request — long):*

```text
Bonjour [PRÉNOM_DEST],

La psychologue [NOM] vous en a peut-être parlé, [PRÉNOM_ENFANT] a été diagnostiquée [DIAGNOSTIC] en [MOIS]. Nous sommes en plein ajustement de sa médication et toutes vos observations seraient fantastiques pour nous.
De plus, [PRÉNOM_ENFANT] n'est pas parfaitement bilingue anglais francais, et aura peut être des difficultés particulières au niveau du vocabulaire ou de l'écriture de certains sons.

Serait il possible de se prévoir un appel ou une discussion pour approfondir ces sujets?

Merci beaucoup!
[PRÉNOM NOM] et [PRÉNOM_CONJOINT NOM]
```

---

## Register 3 (FR) — Brokers and Transaction Follow-Ups

**Scope:** French exchange in an ongoing thread with a broker (real estate, mortgage) or service provider after multiple back-and-forth emails.

**Mechanical rules:**
- **Pronoun:** `vous` or collective address (`Bonjour Messieurs,`); may omit the salutation when replying inside an active thread.
- **Opening:** `Bonjour,`, `Bonjour Messieurs,`, or direct entry without salutation (`Dans mes emails j'ai retrouvé ça:`).
- **Idea order:** 1) Quantified status or quoted item found in emails; 2) Blocker or discrepancy observed; 3) Closed question or next-step check (`Est-ce anormal?`, `Faut il que je contacte...`, `Savez-vous m'indiquer...`).
- **Length:** 43–75 words (mean: 57 words), 4–5 short paragraphs, mean 14 words per sentence.
- **Punctuation:** Zero space before `?`, `!`, and `:`. At most one `!` on the closing (`Merci à vous!`). Straight quotes (`"..."`) to quote an email excerpt.
- **Closing:** `Merci,` followed by `[PRÉNOM]` on the next line (no blank line), or `Merci à vous!`, or simply `[PRÉNOM]` alone after the final question.
- **Observed lexicon:** `emails`, `Savez-vous m'indiquer`, `Faut il que`, brief pragmatic remarks without a conjugated verb (`[JOUR DATE] donc. Pas tout à fait pratique mais on va faire avec.`).

**Anonymized examples:**

*Example 1 (follow-up with quote — medium):*

```text
Dans mes emails j'ai retrouvé ça:

"[CITATION EXACTE DU COURRIEL DU NOTAIRE]"

[JOUR DATE] donc. Pas tout à fait pratique mais on va faire avec.

Merci à vous!
```

*Example 2 (clarification request to two recipients — medium):*

```text
Bonjour Messieurs,

J'essaie de retrouver la somme que je dois conserver dans mon compte en banque pour la signature de la maison. Avec tous les papiers j'ai du mal à la retrouver.

Savez-vous m'indiquer (ou m'indiquer comment retrouver) la somme que je dois avoir dans mon compte le jour de la signature?

Merci,
[PRÉNOM]
```

*Example 3 (quantified explanation and questions — long):*

```text
Bonjour,

Nous avons deux rendez-vous avec le notaire: un [PÉRIODE_1] et un [PÉRIODE_2]. Nous avons également signé un avis de divulgation des frais qui était générique. Je n'ai pas d'état de compte, ni envoyé d'argent à ce jour. Est-ce anormal?

Cote [BANQUE] ils confirment me prêter la somme de [MONTANT_1] (lettre d'acceptation). La dernière offre que nous avions faite était de [MONTANT_2].

Faut il que je contacte le notaire?

[PRÉNOM]
```

---

## Register 4 (EN) — English Interlocutors

**Scope:** Any email in English (bank advisor, English-speaking clinic, landlord, external support).

**Mechanical rules:**
- **Opening:** `Hello,` (clinic/external), `Hello [PRÉNOM_DEST]!` (landlord/acquaintance), or `Good morning and thank you so much for your close follow up.` continuing immediately into the first sentence on the same line without a line break.
- **Idea order:** 1) Context or status of completed action; 2) Logistical details or follow-up nudge; 3) Clear request or document handoff.
- **Length:** 24–85 words (mean: 56 words), 3–4 paragraphs, mean 12 words per sentence.
- **Punctuation:** Standard English punctuation (no space before `?` or `!`). Occasional `...` in a chaser to convey waiting (`I have no acknowledgement from you...`).
- **Closing:** `Thanks`, `Thanks again` + `[PRÉNOM]` on the next line, or `Cheers` + `[PRÉNOM] and [PRÉNOM_CONJOINT]` on the next line (no comma after `Thanks`, `Thanks again`, or `Cheers`; no blank line before the name).
- **Observed lexicon:** Systematic contractions (`weren't`, `can't`, `don't`), `Feel free to...`, `Do note that...`, `let us know if you need anything else`, `Could you send us...`.

**Anonymized examples:**

*Example 1 (chaser after no reply — short):*

```text
Hello,

Did you receive my previous email or my phone calls? I have no acknowledgement from you...

Could you send us [PRÉNOM_ENFANT]'s report?

Thanks
```

*Example 2 (bank follow-up with attachment — medium):*

```text
Good morning and thank you so much for your close follow up. The account has been provisioned, we weren't aware that the [TAXE] was not included in our notary quote.
It will be fine to take the first payment tomorrow.

Here is the insurance letter, let us know if you need anything else

Thanks again
[PRÉNOM]
```

*Example 3 (absence explanation and logistics — long):*

```text
Hello [PRÉNOM_DEST]!

We are in [PAYS] at the moment. We switched our SIM cards and can't communicate by phone.

We will be back on the [DATE_1]. Feel free to organize visits in our absence, just let us know so we know if anyone has been in the house. Do note that the house is full of boxes though. We booked the movers for the [DATE_2] and will do a final clean up after that.

Cheers
[PRÉNOM] and [PRÉNOM_CONJOINT]
```
