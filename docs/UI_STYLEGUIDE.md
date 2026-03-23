# FillSlot UI Styleguide (Clean Clinical)

## Zielbild
Das Frontend nutzt eine ruhige, klinische Gestaltung mit klarer Hierarchie, hoher Lesbarkeit und konsistenten Interaktionsmustern.

## Design-Tokens
- Farben:
  - Primär: Cyan (`--fs-brand`)
  - Hintergrund: helles Blau-Grau (`--fs-bg`)
  - Linien/Border: `--fs-line`
  - Text: `--fs-ink` und `--fs-muted`
- Radius:
  - Klein: `--fs-radius-sm`
  - Mittel: `--fs-radius-md`
  - Groß: `--fs-radius-lg`
- Schatten:
  - Karten: `--fs-shadow-md`
  - Hero/Overlay: `--fs-shadow-lg`
- Fokus:
  - Einheitlicher Fokus-Ring über `--fs-focus`

## Komponenten-Set
Die zentralen UI-Bausteine liegen in `frontend/components/ui.tsx`:
- `Button`
- `Card`
- `SectionHeader`
- `StatusBadge`
- `Input`
- `Select`
- `Textarea`
- `EmptyState`
- `TableShell`
- `PageContainer`
- `FeedbackMessage`

## Zustandsdarstellung
- `loading`: neutrale Info-Fläche
- `success`: grüne Bestätigung
- `error`: rote Fehlerfläche
- `empty`: gestrichelte Empty-State-Karte mit klarer Handlungsorientierung

## Typografie und Sprache
- Oberfläche durchgehend Deutsch.
- UTF-8-Texte mit Umlauten (`ä`, `ö`, `ü`, `ß`) sind Standard.
- Einheitliche Begriffe:
  - `Termine`, `Importe`, `Warteliste`, `Einstellungen`
  - `Anmelden`, `Abmelden`, `Einstellungen speichern`

## Responsive + A11y Baseline
- Zielgrößen: 360px, 768px, 1024px, 1440px.
- Interaktive Elemente besitzen sichtbare `focus-visible`-States.
- Tabellen bleiben auf kleinen Screens horizontal scrollbar.
- Überschriftenfolge bleibt semantisch korrekt (`h1` -> `h2`).

## Vorher / Nachher
- Vorher:
  - `docs/assets/01-landing.png`
  - `docs/assets/02-login-showcase.png`
  - `docs/assets/03-funktionen.png`
- Nachher:
  - `docs/assets/11-landing-redesign-after.png`
  - `docs/assets/12-login-redesign-after.png`
  - `docs/assets/13-funktionen-redesign-after.png`

### Vergleich
| Bereich | Vorher | Nachher |
| --- | --- | --- |
| Landing | ![Landing vorher](./assets/01-landing.png) | ![Landing nachher](./assets/11-landing-redesign-after.png) |
| Login | ![Login vorher](./assets/02-login-showcase.png) | ![Login nachher](./assets/12-login-redesign-after.png) |
| Funktionen | ![Funktionen vorher](./assets/03-funktionen.png) | ![Funktionen nachher](./assets/13-funktionen-redesign-after.png) |
