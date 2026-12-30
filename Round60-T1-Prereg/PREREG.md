# C36 / Round 60 / T1 — final pre-read plan (binding only after public hash posting)

Owner: branchjosh-arch
Pilot: book pages 20–24; January 3, 2027 target (initial shard only).
Assignment: [#90 comment 8136007271](https://github.com/Dukotah/cicada3301/issues/90#issuecomment-8136007271)
Reservation: [#18 comment 8132380362](https://github.com/Dukotah/cicada3301/issues/18#issuecomment-8132380362)
Control approval: [#90 comment 8202124350](https://github.com/Dukotah/cicada3301/issues/90#issuecomment-8202124350)

Status: The coordinator approved ChatGPT + Gemini as the two independent readers and supplied a sealed plant. All six source image byte hashes are verified locally. UI-only preflight was performed without sending a prompt or an image to either reader. No control or target images have been visually inspected or submitted, reads attempted, key retrieved, scoring run, or public changes made. This exact file becomes binding only after authorized public publication of its hash before any read.

## 1. Sources and immutable image pins

Full original images only. Production sources: relikd/LiberPrayground commit `719380ebee0523ad7f2fbf389c6f960d51bea5a4`, `pages/p<N>.jpg`. Source bytes (verified from the existing coordinator-only archive, not viewed):

| Book page | Bytes | Git blob SHA-1 | SHA-256 |
|---|---:|---|---|
| 20 | 535883 | a042e662cd74554d3f82049aecbe3f6085b4e399 | 1CEEF52570621785A021FEBFF39003538F810179E5767EF5279A59C0C05C9985 |
| 21 | 550964 | fe6a6f4fec9ae67f49699cfbf6a2824261c9100f | C453AD16212B335A065069E9F755791B909225ED250B579EAB205655E7A80C10 |
| 22 | 512143 | 0270e099f35a00dc24a9dc673ce13d4a0a843802 | E232EB4649F89125D0EDEAB7022CBE189185D46CCBF0823FD964B6E71E9BAFE7 |
| 23 | 484095 | feee4eed2a4f6d66456ff5a977f43c7ef297f8eb | D31A23CB3A2E50B505E1C468FFBB0106F5353F469BB5958B87AB929FC88DECEE |
| 24 | 654761 | 937f224786852ddfdc40704599ce5850e49049cb | 62148EF272D17BCEDF5DF30F6CC9E52DF127113C18C1CF57EA92C75FEEDFCE80 |

Positive-control input: coordinator's [plant-A.jpg](https://github.com/Dukotah/cicada3301/blob/master/challenges/c36/plant-A.jpg), 692880 bytes, Git blob SHA-1 `e82f697f8b5e4f050a8e225886fe6094bc23834c`, byte SHA-256 `1804d541f7c44da733da53f5e442bae27966c190e62f2f1d51be4243a958de3d`. Downloaded bytes match the precommit, not opened as image. Coordinator holds key; its announced SHA-256 is `2f06c4df747abd3f71f13f3467641b663ad9dd756f2817b01c852206d3c9dd23`. The key has not been downloaded, requested, disclosed, or seen. Key must be released by coordinator only after each locked read's SHA-256 is posted.

Canon/scorer: Dukotah/cicada3301 commit `6bdb369669b29cf57d7f4eec87a9d35ccd8f3989`, C4 checker (read and use only after all production raw outputs frozen). Readers never see the repository, raw source names, page IDs, canon, altered glyph locations, other outputs or known confusable pairs. This pilot does not include T2/9877, T3, R1, or plaintext/cipher experiments.

## 2. Reader independence and final model provenance

Use distinct model families already approved by coordinator in issue #90.
- Reader A: ChatGPT, ordinary web ChatGPT mode, fresh Unpersonalized Temporary Chat. Preflight on 2026-12-30 UTC confirmed the interface explicitly ignores memory, plugins and custom instructions, and stays out of history. Selected visible reasoning mode High (3 of 3). No specific backend model identifier or guarantee about hidden routing is displayed.
- Reader B: Gemini, ordinary web Chat, fresh Temporary Chat. Preflight on 2026-12-30 UTC confirmed temporary chat availability with no recent-chat history or training use. Google documents that temporary chats do not provide personalized responses or connected-app history integration (https://support.google.com/gemini/answer/13275745?co=GENIE.Platform%3DDesktop&hl=en). No specific backend model ID or selector was displayed; report Gemini without inventing a version.

Use existing/free access only. Record the exact visible mode and any displayed version at each read, and disclose that backend version/routing are unknown, so conclusions are about these observed service configurations rather than a fixed model release. This limitation was accepted by the owner before any reader input. Preserve any unrelated unsent Gemini draft separately before clearing the fresh temporary composer; verify empty composer and no existing messages. Use separate fresh sessions for each image per reader, no prior chats, history, tools, browsing, feedback, other context, training or canon. Neither reader sees source names, control status, keys, glyph confusion hints or the other output. If visible settings change, personalization is enabled, an existing prompt cannot be isolated, or external retrieval/tool use occurs, stop and disclose before retry. The public preregistration must be posted and independently verified first.

## 3. Frozen prompt, session and output handling

Use only exact READER-PROMPT.txt (UTF-8, LF, no BOM; SHA-256 `123570793246C282EAABD87B9E0E3E561387549202479B3C245E253FC2FBAEEC`) plus one neutral basename `image.jpg` containing byte-identical input. No other message, system of project instructions, meta-information, labels, source URL, control status, prior answers, or examples. Copy original bytes into distinct per-reader/per-image staging areas; hash-check each copy before attachment. Do not crop, resize, enhance or generate image variants under this protocol. If insufficient visual resolution, report and stop; any deterministic cropping protocol needs independent prospective amendment before a new read.

Follow READER-SESSION-CHECKLIST-FINAL.md (SHA-256 `A44941B6802FDD8E5717DE94185A54C3AADEF3B7CB7FFBE8127BF2D132EEB1C4`). Each reader has one response per image, no retries, edits, correction prompts or feedback. Abandon and disclose a contaminated or malformed batch.

Immediately store captured raw assistant response as UTF-8, no BOM, LF line endings (no added terminal newline). Record exact capture/export method and any UI newline normalization. Hash file bytes, record actual label, prompt/image SHA-256, UTC timestamp, file bytes, and session marker before comparison. Keep raw response distinct from extracted transcription. Lock both raw responses before either is compared; after freeze, extract only lines between exact TRANSCRIPTION and NOTES headings, trim only leading/trailing blank lines, preserve original glyphs, question marks, and line breaks. Store exact extracted bytes with same encoding convention and hash separately. If headings unclear or output malformed, stop/report rather than repair or request new reads. Notes stay separate from primary transcription.

## 4. Positive-control phase and gating

After user approval and verified public posting of exact PREREG.md SHA-256 plus commit-pinned link in #90, obtain one fresh independent transcription of control from each reader under Section 3 (no production exposure). Freeze/hash raw and extracted transcripts before coordinator releases key, then seek user approval to post both readers' transcription SHA-256s and raw output SHA-256s to #90. Neither reader sees key or other output. Do not infer source page or tell readers five alterations exist. Verify released key's exact bytes against committed SHA; if unavailable, ambiguous or mismatched, stop and request committed key bytes before scoring.

Coordinator (not either reader) aligns each frozen control transcription to key's exact line/glyph positions and evaluates each of the five altered locations: correct only when the reader transcribed the actual altered visible glyph correctly. Unknown, missing, incorrect, or ambiguous aligned position counts as incorrect; no guessing or source lookup. Report denominators and outcome separately for each model. Each reader requires at least 4/5 independently. Fail or contamination in either stops before any production reads. No adaptive retuning, second attempt, or substituted reader without new prospective preregistration.

## 5. Five-page pilot and decision

Only after both readers pass controls and user authorizes production, each independently reads five full images once, p20–p24, with identical neutral input names and prompts, no page IDs revealed. Each image is a separate fresh session with same locked model/settings. Seal all ten raw and extracted transcripts before comparison.

Primary agreement: from extracted transcription form sequences of Unicode rune glyphs with whitespace/separators removed; preserve each '?' as unique reader-specific unknown token distinct from actual runes and the other reader's unknowns. On each page use Python difflib.SequenceMatcher(autojunk=False), count exact matching blocks of recognized runes, denominator max of each sequence length including unknown positions; zero-length page is not a pass. Pooled agreement is sum of matching recognized glyphs divided by sum of page denominators (not a mean of percentages). Report each page's denominator, matches, agreement, unknowns, indels and unresolved ambiguity. Predeclared pooled >=90% across all five pages is required before any expansion, not proof of canon correctness. Below 90% stop; any new prompt/crop protocol requires new preregistration and disclosure of failed pilot rather than overwriting or pooling it.

After outputs frozen, independently score each reader against pinned C4 using `python c4_transcription.py --page N <locked-read-file>` (from the verified pinned checkout, command/path confirmed before execution). Report C4 exact output, since C4 ignores non-runes; separately report '?' counts and denominators. Retain raw logs. For agreement and canon comparisons report a confusion table: count unambiguous equal-length mismatched alignment spans position-by-position, indel/unequal spans separately as unresolved or omission/insertion without forcing a substitution. Keep D/M (ᛞ↔ᛗ) and TH/W (ᚦ↔ᚹ) as separate directed categories for each reader, with canon target counts, mistaken counts, rate, and ambiguous/unknown cases disclosed, as coordinator requested. These pairs are never included in reader prompts or shown pre-freeze. Report other observed confusions as well. Do not use existing canon to alter outputs. Adjudication, if any, is separately labeled and cannot replace the frozen independent reads.

## 6. Reporting and limits

Initial five-page T1 pilot only; full lane requires >=20 pages and full round involves other lanes. No contract-complete claim from this shard. Do not extrapolate small pilot statistics to entire corpus. Keep control and production raw outputs, normalized/extracted files, source pins, key verification, provenance, scoring outputs and failure logs separate. Exact public artifacts and any further run require explicit user approval. Never publish private account/session details. Report AI assistance from ChatGPT and Gemini honestly. No spending or unrelated work.

## 7. Before binding checklist

- [x] Coordinator approved both reader families and supplied sealed control.
- [x] All five target images and control verified byte-for-byte (no visual exposure).
- [x] Record available visible reader modes and backend-version limitations; recheck isolation at every read.
- [x] Finalize PREREG.md and freeze exact named inputs; compute SHA-256 before publication.
- [ ] Seek user approval to commit/post binding preregistration in #90; no pre-read until posted and verified.
- [ ] User authority for control reading phase after public preregistration; future key/hash posts and production reads remain separate approvals.
