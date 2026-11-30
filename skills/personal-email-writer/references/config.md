# User Configuration (Dummy Placeholders — Customize Before Use)

Replace every `[CHANGE_ME: ...]` value below with your personal settings before activating `personal-email-writer`. Keep personal names and household identifiers in this file rather than in `SKILL.md` for safe public sharing and versioning.

## 1. Sender & Household Identity

- `sender_first_name`: `[CHANGE_ME: PRÉNOM]`
- `sender_full_name`: `[CHANGE_ME: PRÉNOM NOM]`
- `partner_first_name`: `[CHANGE_ME: PRÉNOM_CONJOINT]`
- `partner_full_name`: `[CHANGE_ME: PRÉNOM_CONJOINT NOM]`
- `children_first_names`: `[CHANGE_ME: PRÉNOM_ENFANT_1, PRÉNOM_ENFANT_2]` *(Optional: used when referencing a child in school, daycare, or clinic emails.)*

## 2. Placeholder Fallback & Default Signature Conventions

- **Unconfigured fields:** If a required identity field still contains `[CHANGE_ME: ...]` and the user did not supply the name in chat, output the clean uppercase placeholder (`[PRÉNOM]`, `[PRÉNOM NOM]`, `[PRÉNOM_CONJOINT]`, `[PRÉNOM NOM] et [PRÉNOM_CONJOINT NOM]`, `[PRÉNOM_ENFANT]`). Never invent a real-sounding name.
- **Signature defaults by register** *(apply once solo vs. couple is explicit in the prompt or unambiguous from `"je"` vs. `"nous"`)*:
  - **Register 1 (FR Public bodies / notaries / clinics / insurers):** `[PRÉNOM NOM]` on formal or first-contact inquiries (`Merci,`, `Merci d'avance`), or `[PRÉNOM]` on document validation follow-ups (`Cordialement`).
  - **Register 2 (FR School & daycare):** `[PRÉNOM]`, `[PRÉNOM] et [PRÉNOM_CONJOINT]`, or `[PRÉNOM NOM] et [PRÉNOM_CONJOINT NOM]` (for longer updates to a teacher or specialist); omit the signature on ultra-short active-thread replies.
  - **Register 3 (FR Brokers & transaction follow-ups):** `[PRÉNOM]` solo (`Merci,\n[PRÉNOM]` or `[PRÉNOM]` alone after the final question), or `Merci à vous!` with no name on brief thread updates.
  - **Register 4 (EN Interlocutors):** `[PRÉNOM]` (`Thanks again\n[PRÉNOM]`), `[PRÉNOM] and [PRÉNOM_CONJOINT]` (`Cheers\n[PRÉNOM] and [PRÉNOM_CONJOINT]`), or bare `Thanks` on short follow-up nudges.
