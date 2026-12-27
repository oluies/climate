# Review guidelines

This repository is the 2026 revised edition of David MacKay's *Sustainable Energy, Without the Hot Air*, built with Quarto. Most changes are book prose, figures and the data steps that draw them, not application code. Review them for correctness of numbers and sources first, house style second.

## What to check

### Numbers and sources

- Every number in new prose, captions, alt text and the changelog must match the committed CSV in `data-refresh/` or the source the footnote cites. Recompute ratios, shares and per-person figures; this is where most real errors are.
- Per-person figures use the book's unit, kWh per person per day (kWh/d). Check the division: annual kWh per person / 365, or TWh × 10⁹ / population / 365.
- Every new factual claim needs a footnote with a source, and the source must say what the text says. Flag a number with no source, a footnote that sources only part of a sentence, and units or tax bases that are mislabelled (for example a Eurostat price "excluding VAT" described as "all taxes included").
- Comparisons must be in one unit and one currency, or say how they convert.
- Estimates from journalists, press releases or a single company are fine if the text says what they are.

### House style for new 2026 prose

- No bold anywhere in new prose, including run-in headings. Italics are fine.
- No em dashes in new prose. Use a comma, colon, parenthesis or a new sentence.
- New chapters open with an italic editor's note saying the chapter is not MacKay's writing.
- New or replaced figures carry `*Added in the 2026 revision.*` in the caption, a `<span class="figurenumber">Figure NN.N.</span>` label, alt text that states the plotted values, and a footnote naming the `Refresh.scala` step and the `figures/*.py` script.
- Thousands are separated with a space in prose: 2 775 TWh, 10 368.

### Figures and data steps

A generated figure is five artefacts, and a change to one usually needs the others:

1. an `@main` step in `Refresh.scala`, run as `mill Refresh.scala <step>`, writing `data-refresh/<name>.csv`;
2. a `figures/<name>.py` uv script taking the CSV and an output path;
3. the SVG in `without-hot-air/Images/fig-<name>.svg`;
4. the caption and footnote in the chapter;
5. an entry in the change log in `book/index.qmd`.

Check that steps fail loudly (`require`) on a missing or reshaped source rather than writing a wrong CSV, and that figure scripts save with `metadata={"Date": None}` so a re-render with unchanged data is byte-identical. Scala via Mill comes first; Python only as uv scripts with inline dependencies.

### Book structure

- A new chapter must be added to `book/_quarto.yml`, to the new-chapters table in `book/index.qmd`, and to the link check in `.github/workflows/linkcheck.yml`.
- Change-log rows in `book/index.qmd` are a grid table: every row is exactly 188 characters, and a callout title is at most 60 characters, since the callout markup takes 76 of the 136-character column.

## Known non-issues

Do not flag these.

- MacKay's own text: his bold, em dashes, spelling, `../Text/chapNN.xhtml` links and 2008 figures are reproduced unchanged on purpose. Only new 2026 material follows the house style.
- Change-log lines that look longer than 188 when counted in bytes. The rule is characters; å, ä, ö and — are multi-byte.
- Large SVG diffs. Figures are regenerated whole; check the CSV and script diff instead.
- Footnote labels such as `[^1]` repeated across chapters. `book/scripts/prep_book.py` namespaces them per chapter.
- Raw downloads under `data-refresh/api-cache/` and the other ignored caches listed in `.gitignore`. Only the derived CSV is committed.
- A generic `User-Agent` header on a download. Some sources (EIA) refuse the HTTP library's default.
- Commit messages in Swedish written without å, ä and ö.
