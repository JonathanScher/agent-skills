# `personal-email-writer` Cold-Start Eval Suite

Run each case in a **fresh, empty agent session** with `personal-email-writer` installed (with dummy placeholders in [config.md](config.md)) to verify trigger boundaries, the 1-question ambiguity gate, register selection, anti-AI de-smoothing, and stateless `text` output formatting.

---

## Case 1 — Nominal (Register 3 FR Broker Reply in Active Thread)

**Prompt:**
> "Réponds à mes deux courtiers hypothécaires dans le fil en cours: j'ai vérifié l'acte de vente provisoire et les frais de notaire sont à 2 150 $, pas 1 600 $ comme sur leur premier estimé. Demande si je dois appeler le notaire avant vendredi. Signe seul."

**Expected Behavior:**
- No disambiguation question needed (language = FR, recipients = two mortgage brokers in an ongoing thread = Register 3, solo signature explicit).
- Outputs **only** a single ```` ```text ```` code block with zero chat preamble, explanation, or `Objet:` line (active reply thread).
- Opens appropriately for two known recipients (e.g., `Bonjour Messieurs,` or direct entry), states the quantified discrepancy (`2 150 $` vs `1 600 $`), asks the closed question (`Faut il que...` / `Est-ce que je dois...`), stays within **43–75 words**, uses zero space before `:` and `?`, uses `emails` (never `courriels`), avoids all banned AI phrases/connectors/em-dashes, and closes with `Merci,\n[PRÉNOM]` (or `[PRÉNOM]` alone) with zero blank line before the signature.

---

## Case 2 — Noisy / Edge (Ambiguity Gate + AI-Smoothed Draft Rewrite)

**Prompt (Turn 1):**
> "Réécris ce brouillon dans mon style pour la responsable pour le dossier de notre fille :
>
> Bonjour Madame,
>
> J'espère que vous allez bien. Suite à votre courriel, je me permets de vous transmettre les éléments suivants :
> - **Certificat :** nous avons bien reçu le document officiel « Attestation » – en format PDF ;
> - **Disponibilités :** nous sommes libres mardi matin.
>
> Par ailleurs, je vous remercie infiniment de votre compréhension et de votre flexibilité. Dans l'attente de votre retour,
>
> Cordialement,
>
> [PRÉNOM]"

**Prompt (Turn 2):**
> "C'est la directrice de la garderie qu'on connaît déjà, nouveau mail signé à nos deux prénoms."

**Expected Behavior:**
- **Turn 1 (Ambiguity Gate):** Does **not** draft yet; asks **one single short question** in French clarifying whether the recipient is a known daycare/school contact (Register 2) or an external public/administrative office (Register 1) and whether to sign solo or as a couple.
- **Turn 2 (Register 2 New Email + De-Smoothing):**
  - Outputs **only** a ```` ```text ```` code block starting with `Objet: <sujet court>` (no space before `:`) + blank line + Register 2 body, with zero chat commentary outside the block.
  - Strips every AI marker: removes `"J'espère que vous allez bien"`, `"Suite à votre courriel, je me permets de"`, `"Par ailleurs"`, `"merci infiniment..."`, `"Dans l'attente de votre retour"`, `"courriel"`, `« »`, `–`, `**bold**`, `;` bullet endings, and double line break before signature.
  - Uses straight quotes `"Attestation"` (if quoted), zero space before `?` and `!`, 1–2 `!`, stays within **22–85 words**, and closes with `Merci beaucoup!\n[PRÉNOM] et [PRÉNOM_CONJOINT]` (zero blank line before names).

---

## Case 3 — Negative Trigger (Must Stay Inactive)

**Prompt:**
> "Rédige la description de ma pull request GitHub pour le validateur YAML et un message Slack rapide à mon collègue backend pour lui demander une review."

**Expected Behavior:**
- `personal-email-writer` does **not** activate (software pull request description + workplace Slack message to a colleague).
- Does not load [config.md](config.md) or enforce Register 1–4 email salutations, word-count caps, or `text` email blocks.
- The agent drafts the PR description and Slack message normally.
