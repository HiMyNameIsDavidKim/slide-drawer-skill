# Language Notes

`slide-writing.md` holds the rules that hold in any language. This file holds what changes with the language you are writing in — which constructions the language makes too easy, how it breaks lines, and what the CSS needs.

Read the section for your deck's language after reading `slide-writing.md`.

## Contents

- [Choosing the deck language](#choosing-the-deck-language)
- [Korean](#korean)
- [English](#english)
- [Mixed-language decks](#mixed-language-decks)

---

## Choosing the deck language

Decide before writing the outline, and put the decision in the outline table so it is approved along with the structure. Switching later means rewriting every sentence, because the rules that apply change.

Priority:

1. **The user names a language** — use it.
2. **A source document exists** — write the deck in the source's language. A deck that translates its source silently loses the source's terminology, and terminology drift is one of the recurring rework causes.
3. **The audience is stated and differs from the source** — ask. Translating for a different audience is a real request, but it is a different job from building a deck, and it doubles the wording work.
4. **Nothing indicates either way** — write in the language the user is speaking to you in.

## Korean

### Unbounded pre-modification

Korean places modifiers before the noun with no structural limit, so a claim can be packed into one noun phrase that is fully grammatical and impossible to parse on one read. This is `slide-writing.md` § pattern 1, and Korean is where it does the most damage.

```
✗ 캐시 키를 의존성 목록 기준으로 바꿔 빌드 시간을 줄인 워크플로
```

Three actions are stacked in front of one noun — changing the key, measuring the result, and rebuilding the workflow. The reader has to work out which one is the subject.

```
✓ 캐시 키를 의존성 목록 기준으로 바꿨습니다. 빌드 시간이 절반으로 줄었습니다.
```

When a noun phrase runs past about fifteen syllables of modifier, split it into a sentence with a verb.

### Sino-Korean compression

Sino-Korean compounds are shorter and feel more precise while writing. They are denser to read, and slides are read once.

```
✗ 캐시 미적중을 상술하는 대신, 키 산정 방식을 네 항목으로
  세분하여 각 항목에 시정 조치를 부기했습니다.

✓ 캐시가 언제 빗나가는지 하나씩 확인했고, 항목마다 어떻게 고칠지 적었습니다.
```

`상술하는`, `세분하여`, `부기했습니다` each cost a translation step, and the cost compounds across a slide. Longer and plainer wins.

The same applies to terms of art. A word borrowed from a formal discipline reads as precise while writing and as noise to an audience that does not share that discipline. Prefer the plain word, or keep the English term when that is what the team actually says out loud.

### Do not translate a term that reads worse in Korean

Translating a metric or a term of art into Korean often produces a word nobody in the field uses. When that happens the English original is the clearer choice, and transliterating into Hangul is worse than either — it reads as neither language.

```
✗ 불안정 테스트         ✓ flaky test
✗ 찬 시작              ✓ cold start
✗ 백분위 99 지연        ✓ p99
```

Each of these was written in Korean first and changed on review, and a Hangul transliteration was rejected in turn as a middle step. The test is whether a practitioner in this field would say the Korean word out loud. If they would say the English one, write the English one.

This does not license English everywhere. Ordinary prose stays Korean — it is the named metric, entity, or technique that keeps its original form. `slide-writing.md` § Terminology has the general rule.

### Negation

Korean negation stacks easily — `아니었습니다` plus `~하지 않고` in one sentence is natural to write and slow to read. Prefer a comparison that states both terms positively and ranks them, in the shape `A보다 B를 먼저 봤습니다`.

```
✗ 빌드 시간 단축이 목적은 아니었습니다. 느린 수치를 감추지 않고,
  어느 단계가 시간을 쓰는지 나눠 본 것을 결과로 봅니다.

✓ 총 시간보다 어느 단계가 시간을 쓰는지를 먼저 봤습니다.
  단계마다 따로 재서 느린 구간을 짚었습니다.
```

### First person

Drop `우리`. In a report deck the author is implied, and naming them reads as slightly defensive.

### Sentence style — pick one ending, hold it everywhere

Korean marks politeness in the verb ending, so a mixed deck is not a matter of taste; it reads as two documents stapled together. This is the failure that needs an explicit rule, because each line looks fine in isolation.

**Body text is `~습니다` / `~합니다`.** Every card body, every lead, every note. A report deck is spoken to an audience.

**Titles take a noun ending or `~습니다`. Never `~다` plain form.**

```
✗ ② Build · ③ Test. 컴파일과 실행을 갈랐다
✗ 구간 1. 콜드 캐시. 재사용하지 못했다
✓ 단계 상세: ② Build · ③ Test
✓ 콜드 캐시: 키가 어긋나 재사용하지 못한 구간
✓ 캐시 미스와 캐시 건너뛰기는 서로 다른 사건입니다
```

`갈랐다` / `않았다` / `한다` are the written-report register. Beside a body that says `~했습니다`, they read as a different author. On the reference deck 9% of titles used the plain form and it was tolerated; on a deck built from an earlier version of this skill 21% did, and the titles were the reviewer's first complaint.

**Card headings (`.ch`) follow the same choice as titles**, and all cards in one grid share it. If one heading is a noun phrase, none of its siblings is a full predicate.

**Do not translate the English examples in this skill literally.** They are written to show a structure, not to supply Korean wording. An observed run rendered an English placeholder word for word and produced a cover title that was grammatical Korean and not a sentence any Korean speaker writes. Write the Korean from the source document's own vocabulary and check it reads as native.

**But conventional labels are translated, and into the ordinary Korean word.** `목차`, `정리`, `구성 요소` — not `Contents`, and not a coined phrase either. Avoiding a literal translation does not mean leaving the English in: a Korean deck whose contents page is titled `Contents` was an observed output of the rule above, and it reads as an unfinished draft. This is separate from the untranslated-term rule below, which covers named metrics and terms of art, not the deck's own furniture.

The four title formats in `slide-writing.md` § Titles hold in Korean with one addition — the noun-phrase format ends in a noun, and the statement format ends in `~합니다` or a noun, never `~다`.

### Line breaking in CSS

```css
body { word-break: keep-all; overflow-wrap: break-word; }
```

Korean breaks at word boundaries, not at characters. Without `keep-all`, the browser breaks mid-word — the observed failure split a Latin identifier from its Korean particle, `Deploy 에/서만`, which is unreadable. Put this on `body` so it covers the deck.

Do not add `text-wrap: balance` on top of `keep-all`. Balancing recomputes break points and can undo the spacing you set deliberately.

### Spacing and punctuation

- A **full-width** card with two or more sentences gets an explicit `<br>`. This was the most requested change after wording itself. Inside a `grid3` card it is the opposite — Korean wraps at word boundaries and a sentence already runs two or three lines at that width, so a `<br>` after it leaves an orphan line. See `slide-writing.md` § Line breaks.
- In **body prose**, do not force a colon where the halves are not label-and-value. Use `.` — a forced colon reads as decoration.
- In a **title**, the colon is the normal form: `주제: <em>주장</em>`. Do not replace it with a period — `캐시 키. 의존성 목록을 기준으로` reads as two sentences sharing a line.
- Keep spacing (띄어쓰기) correct in every rendered string. Errors here are highly visible at 26px.

### Font stack

```css
font-family: "Segoe UI", "Malgun Gothic", "맑은 고딕", system-ui, sans-serif;
```

Set `lang="ko"` on `<html>`. Leading with a Latin face and following with a Hangul face lets both scripts resolve to something installed instead of falling back per glyph, which produces visibly mismatched weights mid-sentence.

## English

### Nominalization

The same failure as Korean pre-modification, arriving by a different route: verbs turned into nouns, then chained with prepositions.

```
✗ The implementation of the validation of the resolved dependencies
✓ Validating the resolved dependencies
```

If a sentence contains three or more `-tion` / `-ment` / `-ance` nouns, it is a paragraph pretending to be a phrase.

### Latinate vocabulary

Prefer the shorter, plainer word. `use` over `utilize`, `show` over `demonstrate`, `end` over `terminate`, `enough` over `sufficient`. This is the English analogue of Sino-Korean compression: the longer word feels more precise while writing and reads slower.

### Title case consistency

Pick sentence case or title case for slide titles and hold it across the deck. Mixing them is the same class of error as inconsistent emphasis position, and it is easier to miss because each title looks fine alone.

Sentence case is the safer default — it handles product names and lowercase identifiers (`npm`, `curl`, `kubectl`) without forcing a decision on every one.

### Balanced headings

```css
.ttl, .cover h1, .sec .st { text-wrap: balance; }
```

For Latin-script decks this evens out multi-line headings so the last line is not a single orphaned word. It is safe here because English has no `keep-all` interaction.

### Dashes

Use an em dash `—` for a break in thought, an en dash `–` for numeric ranges (`2021–2030`), and a hyphen only inside compounds. A hyphen standing in for an em dash reads as a typo at slide sizes.

### Do not uppercase for emphasis

`text-transform: uppercase` on table headers destroys lowercase proper nouns — `npm` and `curl` become `NPM` and `CURL`, which read as different tokens than the ones in the source data. Use weight and color for emphasis, never case. The `.kick` eyebrow is the one place uppercase is intentional, and it holds no data.

## Mixed-language decks

Most technical decks are mixed: prose in one language, identifiers in another.

**Identifiers keep their original form.** Tool names, API names, file paths, config keys, and CLI flags are never translated or recased: `npm`, `kubectl`, `PyMuPDF`, `--raster-if-empty`. A translated identifier cannot be matched against the code.

**Wrap short mixed runs in `.nw`** when a break inside them would be wrong — a document name plus a number, a value plus its unit.

**Set `lang` to the prose language**, not the identifier language. The browser uses it to choose line-breaking rules, and prose is what needs breaking.

**Font stack leads with the script that carries the identifiers**, then the prose script. A Latin face first keeps `kubectl rollout` from rendering in a Hangul fallback face at a visibly different weight.

**Line-break discipline is the thing mixed decks lose first.** Wrap positions in mixed runs are the least predictable part of any layout, and they are also what breaks when a deck is converted to native PowerPoint text — see `restore-export.md` for why that conversion is not used here.
