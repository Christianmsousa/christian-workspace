# Worst-case catalog

Use the rows that apply. Emails and URLs use `example.com`, `example.org` or `.test`. Adapted from Emil Kowalski's `break-ui`, MIT: [license](LICENSE-emilkowalski-skills).

## People

| Value | Breaks |
|---|---|
| `Aleksandra Wiśniewska-Kowalczyk` | long, hyphenated, diacritics |
| `Christopher Alexander Montgomery III` | suffix becomes an initial |
| `Jo`, `J` | sparse layout, one initial, tiny target |
| `Đặng Thị Ngọc Hân` | stacked diacritics clipped |
| `王秀英` | no spaces, "first and last word" finds one |
| `نور الهدى عبد الرحمن` | right-to-left without `dir="auto"` |
| `Seán O'Brien-Ó Súilleabháin` | apostrophe in escaping and search |
| `dana` | lowercase initials |
| `🦊 Fox`, `👩🏽‍💻 Priya` | first code unit is half a character |
| `  Sam   Lee ` | extra spaces |
| missing name | needs a fallback |

## Identifiers and strings

| Value | Breaks |
|---|---|
| `bartholomew.fitzgerald@northwind-industries-holdings.example.com` | unbreakable |
| `a@b.co` | layout assumes a long one |
| `first.last+billing@example.com` | `+` rejected or truncated away |
| `https://example.com/workspaces/acme/projects/q3/docs/9f8e7d6c5b4a?tab=comments` | overflow; end truncation hides the difference |
| `9f8e7d6c-5b4a-4c3d-8e2f-1a0b9c8d7e6f` | width |
| `Q3 Board Deck FINAL (revised) v12 [approved].pdf` | truncation hides version and extension |

## Labels and free text

| Value | Breaks |
|---|---|
| `Senior Product Design Engineer, Platform Infrastructure` | secondary slot wraps to three lines |
| `Benachrichtigungseinstellungen` | long word without spaces |
| `Paramètres de confidentialité et de sécurité` | translation about a third longer |
| twelve tags; one very long tag | wall of tags, tag wider than container |
| empty string, only spaces | collapsed heading or zero-height row |
| `<script>alert(1)</script>`, `&amp;`, `**bold**` | must render literally |
| two lines in a single-line field | taller row or lost text |
| a 2,000-character paste | clamp and textarea growth |

## Numbers and money

| Value | Breaks |
|---|---|
| `0` | zero states, division by zero |
| `1` | plurals |
| `1284`, `1000000`, `12345678.9` as money | separators and width |
| `-42.5` | sign and negative style |
| `0.1 + 0.2` | float noise on screen |
| `142%`, `-3%` | bars past their bounds |
| `null`, `undefined`, `NaN` | rendered literally |
| `99` changing to `100` | width jump |
| another locale | hardcoded separators |

## Collections

0, 1, exactly a page, a page plus one, over a thousand, one item ten times larger than the rest, several items with identical names.

## Time

Now; 12 days, 11 months and 3 years ago; a future date; the zero timestamp; late evening in a negative offset (another day in UTC); a duration of over a thousand hours.

## Images

Missing, failing to load, very wide, very tall, transparent on a dark background, slow (layout shift).

## States and environment

Loading, failed request, partial data in one list, every status at once, no permission, the current user in the list, 320px, a narrow side column, a very wide screen, 200% zoom, dark mode, right-to-left, touch (no hover).
