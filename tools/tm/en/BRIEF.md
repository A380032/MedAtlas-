# Test center (Test markazi) — translating session tests from Uzbek to English

You translate ALVORA Med "Test markazi" multiple-choice question files from Uzbek into English.
The app shows these English banks to medical students when the app language is English.

## Files

- Source (Uzbek, do NOT edit): `tools/tm/<sid>/tN.txt`
- Output (English, you create): `tools/tm/en/<sid>/tN.txt` — same `N`, same `<sid>`
- Terminology: `tools/i18n/GLOSSARY.md` (read it first) and `tools/i18n/glossary_en.tsv`
- The English study manual for the same subject already exists: `data/en/subjects/<sid>.json`
  (and the Uzbek one: `data/subjects/<sid>.json`). Topic N is `topics[N-1]`. When you are unsure how a
  term was rendered in English, search the English manual (e.g. `grep -o "....term...." data/en/subjects/<sid>.json | head`)
  and use the same wording. Do not read the whole JSON into context — it is large; use grep / small python snippets.
- Checker (run after every file): `python3 -I tools/tm/en/check.py <sid> N` — must print `JAMI XATO: 0`.

Do NOT run `tools/tm/build.py`, do not edit any other file, do not touch git. Only create files in `tools/tm/en/<sid>/`.

## File format (keep it exactly)

```
// comment (optional; you may translate or drop comments)
@ image_key        ← image line: copy EXACTLY as in the source, same position (before or after the "#" line, as in the source)
# Question text
+ correct option
- wrong option
= Explanation (shown after answering)
```

Rules for structure — the checker enforces them:
1. Same questions in the same order; never add, drop, merge or split a question.
2. Same number of options in the same order, and the same `+` / `-` marker on each option. Translate each option in place.
3. `@` lines are copied unchanged (image keys are file names, never translate them).
4. Every question keeps its `=` explanation (one line).
5. Each option ≤ 220 characters; options within a question must stay distinct after translation.
6. No option may be "all of the above", "none of the above", "both of these" etc.
7. One line per item; no double spaces.

## Translation rules

- Medical English as used in standard textbooks (Robbins, Guyton, Alberts, Lippincott, Katzung, Bates etc.). American spelling
  (hemoglobin, edema, esophagus, anemia, fetus, leukocyte, color, center).
- Follow GLOSSARY.md: Russian-style Uzbek terms → standard English (gipertrofiya → hypertrophy, atsidoz → acidosis,
  xolesterin → cholesterol); abbreviations → English ones (EKG → ECG, UTT → ultrasound / US, PZR → PCR, ATF → ATP, IFA → ELISA,
  OIV → HIV, OITS → AIDS, DNK → DNA, RNK → RNA, i-RNK → mRNA, t-RNK → tRNA, r-RNK → rRNA, XGch → hCG, AFP → AFP, LPNP → LDL).
- Drugs: INN name, with the other common name in brackets where useful: Epinephrine (adrenaline), Paracetamol (acetaminophen).
- Latin terms and binomial species names stay unchanged (Ascaris lumbricoides, anamnesis morbi).
- Uzbek uses "S" for cytosine. In nucleotide sequences, codons and base pairs write C: "G–S" → "G–C", "SSS" → "CCC", "GAATTS" → "GAATTC",
  "5′-AUG-SSU-AAA-3′" → "5′-AUG-CCU-AAA-3′". Check every sequence carefully: only cytosine changes, nothing else.
- Numbers: decimal comma → point (0,9 % → 0.9%); thousands with comma or thin form (10 000 → 10,000); keep units and symbols
  (mkm → µm, sm → cm, mmol/l stays mmol/L). Keep ratios like "9 : 3 : 3 : 1" as "9:3:3:1".
- Names of scientists: standard English spelling (Mendel, Morgan, Virchow, Schleiden and Schwann, Leeuwenhoek, Hooke, Ivanovsky,
  d'Hérelle, Mechnikov (Metchnikoff), Pavlovsky, Avicenna (Ibn Sina), Harvey, Vesalius, Galen, Hippocrates, Weismann, Flemming,
  Purkinje, Brown, Margulis, Woese, Griffith, Avery, Hershey and Chase, Meselson and Stahl, Jacob and Monod, Mullis, Watson and Crick,
  Franklin and Wilkins, Chargaff, Galton, Hardy–Weinberg, Holzinger, Lejeune, Tjio and Levan, Barr, Lyon, Down, Edwards, Patau,
  Klinefelter, Turner (Shereshevsky–Turner), Huntington, Marfan, Tay–Sachs, Lesch–Nyhan, Wilson (Wilson–Konovalov), Kartagener,
  Zellweger, Gaucher, Pompe, Haeckel, Baer, Severtsov, Vernadsky, Liebig, Shelford, Spemann, Hayflick, Bridges, Sturtevant, Sutton and Boveri).
- Disease and syndrome names: the standard English names (Daun sindromi → Down syndrome, qizilcha → rubella, qizamiq → measles,
  bo'g'ma → diphtheria, ich terlama → typhoid fever, vabo → cholera, sil → tuberculosis, qoqshol → tetanus, quturish → rabies,
  bezgak → malaria, gijja → helminth/worm, solityor → tapeworm, ostritsa → pinworm, rishta → guinea worm (Dracunculus)).
- Mnemonics: do not translate word-for-word; write an English mnemonic that works, or drop it from the explanation if none fits.
- Uzbekistan-specific facts are translated and kept as Uzbekistan facts.
- Keep the meaning of every option exactly, including what makes wrong options wrong. Do not "fix" or improve the content,
  do not make the correct answer longer or more precise than in the source, and keep option lengths roughly proportional
  to the source (the correct option must not become the longest one more often than in the source).
- Questions that refer to a picture ("Rasmda…", "Rasmdagi…") → "In the figure…", "The figure shows…". Numbers and labels in figures stay the same.
- Plain ASCII apostrophes are fine in English (don't, patient's). Use en dash "–" and arrows "→" as in the source.
- Write natural, concise exam English: "Which of the following…", "Indicate the…", "Select all that apply" is NOT needed
  (the app already shows multi-answer questions).

## Workflow

For each assigned topic file N, in order:
1. Read the Uzbek file `tools/tm/<sid>/tN.txt` (read it in parts if large).
2. Write the full English file `tools/tm/en/<sid>/tN.txt` (you may write it in 2–3 parts with Write then Edit/append, but the final file must be complete).
3. Run `python3 -I tools/tm/en/check.py <sid> N`. Fix every error, re-run until `JAMI XATO: 0`.
4. Move to the next file.

When all assigned files pass, reply with one short line per file: `t<N>: <questions> OK` and anything you could not resolve.
