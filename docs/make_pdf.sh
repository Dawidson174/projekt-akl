#!/usr/bin/env bash
# PDF dokumentacji z Markdown: pandoc + typst (spis treści, język polski).
#   docs/make_pdf.sh [plik.md] [plik.pdf]     domyślnie docs/dokumentacja_etap3.md -> docs/dokumentacja_etap3.pdf
# Wymaga: pandoc >= 3.1 i typst (macOS: brew install pandoc typst). Działa w bash 3.2.
# Spis treści z Markdown (sekcja "**Spis treści**" do linii "---") jest pomijany: w PDF zastępuje go spis
# generowany. Nagłówek pierwszego poziomu staje się tytułem dokumentu, rozdziały "## N." pierwszym poziomem.
# Diagramy mermaid nie są renderowane (wymagałyby mermaid-cli): w PDF zastępuje je odnośnik do wersji Markdown.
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
# bez ręcznego spisu treści, mermaid -> odnośnik; odnośniki względne zostają (w PDF prowadzą do plików repozytorium)
awk -v src="$IN" '
  /^\*\*Spis treści\*\*/ {skip=1; next}
  skip && /^---$/ {skip=0; next}
  skip {next}
  /^```mermaid/ {mm=1; print "*Diagram: wersja Markdown dokumentu (`" src "`).*"; next}
  mm && /^```/ {mm=0; next}
  mm {next}
  {print}' "$IN" > "$TMP/in.md"
# tabele: tekst w komórkach do lewej, cienkie linie między wierszami
cat > "$TMP/header.typ" <<'TYP'
#show table.cell: set align(left)
#show table.cell: set par(justify: false)
#set table(stroke: (x, y) => (bottom: 0.4pt + luma(200)))
TYP

pandoc "$TMP/in.md" \
  --from=gfm+tex_math_dollars \
  --to=pdf --pdf-engine=typst \
  --resource-path="$(dirname "$IN")" \
  --shift-heading-level-by=-1 \
  --toc --toc-depth=2 \
  --include-in-header="$TMP/header.typ" \
  -V lang=pl -V region=PL \
  -V toc-title="Spis treści" \
  -V papersize=a4 -V margin.x=2cm -V margin.y=2.2cm \
  -V fontsize=10pt \
  -M date="$(date +%Y-%m-%d)" \
  -o "$OUT"
echo "PDF: $OUT"
