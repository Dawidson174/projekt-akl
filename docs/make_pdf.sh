#!/usr/bin/env bash
# PDF dokumentacji z Markdown: pandoc + typst (spis treści, język polski).
#   docs/make_pdf.sh [plik.md] [plik.pdf]     domyślnie docs/dokumentacja_etap3.md -> docs/dokumentacja_etap3.pdf
# Wymaga: pandoc >= 3.1 i typst (macOS: brew install pandoc typst). Działa w bash 3.2.
# Spis treści z Markdown (sekcja "**Spis treści**" do linii "---") jest pomijany: w PDF zastępuje go spis
# generowany. Nagłówek pierwszego poziomu staje się tytułem dokumentu, rozdziały "## N." pierwszym poziomem.
# Diagram mermaid: w Markdown pod blokiem jest obrazek docs/img/architektura.svg; w PDF blok jest pomijany i zostaje
# sam obrazek. Po zmianie diagramu SVG trzeba wygenerować ponownie (Node.js; etykiety jako tekst SVG, bo typst nie
# wyświetla foreignObject):
#   awk '/^```mermaid/{m=1;next} m&&/^```/{m=0} m' docs/dokumentacja_etap3.md > /tmp/arch.mmd
#   echo '{"htmlLabels":false,"flowchart":{"htmlLabels":false,"wrappingWidth":320}}' > /tmp/mmd.json
#   npx -y @mermaid-js/mermaid-cli -i /tmp/arch.mmd -o docs/img/architektura.svg -b white -c /tmp/mmd.json
set -euo pipefail
cd "$(dirname "$0")/.."

IN="${1:-docs/dokumentacja_etap3.md}"
OUT="${2:-${IN%.md}.pdf}"
for t in pandoc typst; do
  command -v "$t" >/dev/null || { echo "Brak programu: $t (macOS: brew install pandoc typst)" >&2; exit 2; }
done
[ -f "$IN" ] || { echo "Brak pliku: $IN" >&2; exit 2; }

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
# bez ręcznego spisu treści, linii autorów (w PDF pod tytułem) i bloków mermaid (zostaje obrazek pod blokiem)
awk '
  {sub(/\r$/, "")}
  /^\*\*Autorzy:\*\*/ {next}
  /^\*\*Spis treści\*\*/ {skip=1; next}
  skip && /^---$/ {skip=0; next}
  skip {next}
  /^```mermaid/ {mm=1; next}
  mm && /^```/ {mm=0; next}
  mm {next}
  {print}' "$IN" > "$TMP/in.md"
# dokumentacja końcowa: rozdziały szczegółowe jako załączniki (w Markdown są osobnymi plikami z odnośnikami)
if [ "$(basename "$IN")" = "dokumentacja_etap3.md" ]; then
  L=A
  for ch in integracja failsafe; do
    f="$(dirname "$IN")/rozdzialy/$ch.md"
    [ -f "$f" ] || continue
    printf '\n\n' >> "$TMP/in.md"
    awk -v L="$L" '
      {sub(/\r$/, "")}
      /^!\[/ {next}                                   # diagram jest już w rozdz. 1
      /^# / {sub(/^# /, ""); print "## Załącznik " L ". " $0; next}
      /^## [0-9]+\. / {sub(/^## /, ""); print "### " L "." $0; next}
      /^### / {print "#" $0; next}
      {print}' "$f" >> "$TMP/in.md"
    L=B
  done
fi
# tabele: tekst w komórkach do lewej, cienkie linie między wierszami, łamanie między stronami (pandoc opakowuje
# tabelę w figure, domyślnie niełamliwą: długa tabela przechodzi w całości na następną stronę, zostawiając pustą,
# a dłuższa niż strona nachodzi na stopkę); nagłówek tabeli powtarzany na kolejnych stronach; obrazki węższe
cat > "$TMP/header.typ" <<'TYP'
#show figure: set block(breakable: true)
#set image(width: 55%)
#show table.cell: set align(left)
#show table.cell: set par(justify: false)
#show table: set text(size: 9pt)
#set table(stroke: (x, y) => (bottom: 0.4pt + luma(200)))
TYP
# autorzy pod tytułem (zespół projektu, README: rozdz. "Zespół"); uczelnia raz, w linii daty
cat > "$TMP/meta.yaml" <<'YML'
author:
  - Dawid Zieliński
  - Aleksander Terlikowski
  - Krzysztof Terebiński
YML

pandoc "$TMP/in.md" \
  --from=gfm+tex_math_dollars+implicit_figures \
  --to=pdf --pdf-engine=typst \
  --resource-path="$(dirname "$IN")" \
  --shift-heading-level-by=-1 \
  --toc --toc-depth=2 \
  --include-in-header="$TMP/header.typ" \
  -V lang=pl -V region=PL \
  -V toc-title="Spis treści" \
  -V papersize=a4 -V margin.x=2cm -V margin.y=2.2cm \
  -V fontsize=10pt \
  -V page-numbering="1" \
  --metadata-file="$TMP/meta.yaml" \
  -M date="Politechnika Poznańska, $(date +%d.%m.%Y)" \
  -o "$OUT"
echo "PDF: $OUT"
