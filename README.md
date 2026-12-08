<p align="center">
  <img src="https://raw.githubusercontent.com/LEM-HUB/Kaufland-Angebote-next-week/main/custom_components/kaufland_angebote_next/brand/icon@2x.png" alt="Kaufland Angebote – nächste Woche" width="150">
</p>

# Kaufland Angebote – nächste Woche für Home Assistant

Inoffizielle Home-Assistant-Integration, die die **Angebote der darauffolgenden
Woche** aus der öffentlichen Übersicht auf
[filiale.kaufland.de](https://filiale.kaufland.de/angebote/uebersicht.html?kloffer-week=next)
einliest und als **einen Discount-Sensor** mit Produkten, Preisen und
Gültigkeitszeitraum bereitstellt.

Die Integration ist für aktuelle Home-Assistant-Versionen (2025.x / 2026.x)
geschrieben: Einrichtung komplett über die Oberfläche, `DataUpdateCoordinator`,
`runtime_data`, Geräte-Registry und Options-Flow. Sie benötigt **keine
zusätzlichen Abhängigkeiten**, keine Cookies und keinen Login – der Parser nutzt
nur die Standardbibliothek.

## Installation

### Über HACS

1. HACS → Integrationen → Drei-Punkte-Menü → **Benutzerdefinierte Repositories**
2. `https://github.com/LEM-HUB/Kaufland-Angebote-next-week` hinzufügen,
   Kategorie **Integration**
3. „Kaufland Angebote – nächste Woche“ installieren und Home Assistant neu starten

### Manuell

Den Ordner `custom_components/kaufland_angebote_next` nach
`config/custom_components/kaufland_angebote_next` kopieren und Home Assistant neu
starten.

## Einrichtung

**Einstellungen → Geräte & Dienste → Integration hinzufügen → Kaufland Angebote
(nächste Woche)**

| Feld | Bedeutung |
| --- | --- |
| Name | Name des Sensors/Geräts, z. B. `Kaufland Angebote nächste Woche` |
| Aktualisierungsintervall | Abrufintervall in Stunden (1–24, Standard 6) |

Über **Konfigurieren** an der Integration lässt sich das Intervall jederzeit
ändern; der Eintrag wird danach automatisch neu geladen.

## Sensor

Die Entity-ID ergibt sich aus dem Namen, bei `Kaufland Angebote nächste Woche`
also `sensor.kaufland_angebote_nachste_woche`.

* **State**: Anzahl der Angebote der kommenden Woche (z. B. `104`)
* **Attribute**:

| Attribut | Beschreibung |
| --- | --- |
| `market_id` | `national` – die Übersichtsseite liefert bundesweite Angebote |
| `national` | `true` |
| `store` | `Kaufland Deutschland` |
| `offer_week` | Gültigkeitswoche als Text, z. B. `2026-12-14 - 2026-12-19` |
| `valid_from` | erster Gültigkeitstag (`YYYY-MM-DD`) |
| `valid_until` | letzter Gültigkeitstag (`YYYY-MM-DD`) |
| `starts_at` | Beginn der Gültigkeit als Zeitstempel (00:00 Uhr Ortszeit am ersten Gültigkeitstag) |
| `ends_at` | Ende der Gültigkeit als Zeitstempel (23:59:59 Uhr am letzten Gültigkeitstag) |
| `days_until_valid` | Tage bis zum Beginn der Gültigkeit (`0` = heute) |
| `active` | `true`, sobald die Angebote gültig sind |
| `categories` | Angebotsbereiche, die aktuell Angebote enthalten |
| `discounts` | Liste aller Angebote |
| `attribution` | Datenquelle |

Jeder Eintrag in `discounts`:

```yaml
- product: WEIHENSTEPHAN Butter oder Die Streichzarte   # Marke + Produkt
  brand: WEIHENSTEPHAN
  title: Butter oder Die Streichzarte
  price: 1.19                 # Angebotspreis
  old_price: 2.99             # Streichpreis / UVP, sonst null
  discount: 60                # Rabatt in Prozent, null ohne Rabatt
  base_price: 1 kg = 4.76     # Grundpreis-Text, leer wenn keiner angegeben ist
  unit: je 250-g-Packg.
  picture_link: https://kaufland.media.schwarz/is/image/schwarz/00650002
  valid_from: '2026-12-14'
  valid_until: '2026-12-19'
  xtra_price: 0.99            # Preis mit Kaufland Card XTRA, sonst null
  article_id: '00650002'
  offer_id: ART.123456_KAV.3804141
  label: reducedPrice         # reducedPrice | halfPrice | none
  category: Nächste Woche
  category_id: Vorwerbung
  description: '> Aus Rohstoffen pflanzlichen Ursprungs …'
```

### Zeitpunkt der Gültigkeit

Jedes Angebot trägt seine eigene Gültigkeit (`valid_from` / `valid_until`) aus
den Daten der Seite. Zusätzlich berechnet der Sensor daraus:

* `starts_at` – Beginn des ersten Gültigkeitstags als Zeitstempel,
* `ends_at` – Ende des letzten Gültigkeitstags als Zeitstempel,
* `days_until_valid` – verbleibende Tage bis zum Beginn,
* `active` – ob die Angebote bereits gültig sind.

Damit lässt sich der Sensor direkt für Automationen zum Gültigkeitsbeginn
verwenden (siehe unten).

## Beispiele

### Markdown-Karte

```jinja
{% set offers = state_attr('sensor.kaufland_angebote_nachste_woche', 'discounts') %}
{% if offers %}
**Nächste Woche – gültig ab {{ state_attr('sensor.kaufland_angebote_nachste_woche', 'valid_from') }}**
{% for offer in offers %}
- **{{ offer.product }}** – {{ '%.2f'|format(offer.price) }} €
  {%- if offer.discount %} statt {{ '%.2f'|format(offer.old_price) }} € ({{ offer.discount }} %){% endif %}
{% endfor %}
{% else %}
Noch keine Angebote für die nächste Woche veröffentlicht.
{% endif %}
```

### Template-Sensor für ein einzelnes Produkt

```yaml
template:
  - sensor:
      - name: "Kaufland Butter Preis nächste Woche"
        unit_of_measurement: "€"
        state: >
          {% set offers = state_attr('sensor.kaufland_angebote_nachste_woche', 'discounts') or [] %}
          {% set match = offers | selectattr('product', 'search', 'Butter') | list %}
          {{ match[0].price if match else 'unknown' }}
```

### Automation zum Gültigkeitsbeginn

Der Sensor liefert den Zeitstempel `starts_at`; die Automation kann direkt daran
auslösen, sobald die Angebote gültig werden:

```yaml
automation:
  - alias: "Kaufland: neue Angebote sind gültig"
    triggers:
      - trigger: template
        value_template: >
          {{ state_attr('sensor.kaufland_angebote_nachste_woche', 'active') is true }}
    actions:
      - action: notify.persistent_notification
        data:
          title: "Kaufland-Angebote gelten ab heute"
          message: >
            {{ state_attr('sensor.kaufland_angebote_nachste_woche', 'discounts') | count }}
            Angebote gültig bis
            {{ state_attr('sensor.kaufland_angebote_nachste_woche', 'valid_until') }}.
```

Alternativ mit fester Uhrzeit am Gültigkeitstag:

```yaml
triggers:
  - trigger: time
    at: "07:00:00"
conditions:
  - condition: template
    value_template: >
      {{ state_attr('sensor.kaufland_angebote_nachste_woche', 'days_until_valid') == 0 }}
```

## Wie die Daten gelesen werden

Die Übersichtsseite wird mit `?kloffer-week=next` geladen. Sie enthält ihre
kompletten Angebotsdaten als JSON in der Seite
(`window.SSR['<id>'] = {…}`), inklusive maschinenlesbarer Gültigkeiten:

```
props.weekData.nextWeekDates          -> Tage der kommenden Woche
props.offerData.cycles[].categories[] -> Angebotsbereiche
  offers[].salesFrom / salesTo        -> Gültigkeit je Angebot
```

Der Parser liest dieses JSON (kein HTML-Scraping, keine zusätzliche Abhängigkeit)
und wertet ausschließlich den Bereich **„Nächste Woche“** (`Vorwerbung`) aus. Mit
`?kloffer-week=next` füllt Kaufland diesen Bereich mit der vollständigen
Vorausschau der kommenden Woche. Produkte, die die Seite zusätzlich in anderen
Bereichen führt (Kaufland Card XTRA, Aktions-, Bio- oder Saisonseiten), landen
dadurch nicht doppelt im Sensor.

Fehlt der Bereich (z. B. weil Kaufland ihn umbenennt), greift ersatzweise die
Datumsangabe `nextWeekDates` der Seite.

## Hinweise

* Die Seite liefert die **bundesweiten** Angebote; filialgenaue Abweichungen sind
  auf dieser Übersicht nicht enthalten.
* Angezeigt wird die **Vorausschau** der kommenden Woche. Sobald die neue Woche
  auf der Seite zur aktuellen Woche wird, rückt der Sensor automatisch auf die
  darauffolgende Woche weiter – die Gültigkeitsdaten kommen dabei immer aus den
  Daten der Seite, nicht aus einer festen Annahme.
* Angebote werden über die Angebots-ID (`offerId`) eindeutig gehalten; dieselbe
  Artikelnummer erscheint höchstens einmal. Einträge des Bereichs, deren
  Gültigkeit bereits abgelaufen ist (veraltete Seite), werden übersprungen.
* Die Seite ist ca. 1,5 MB groß und wird im Hintergrund geparst; das
  Standardintervall von 6 Stunden ist ausreichend, Angebote wechseln wöchentlich.
* `discounts` wird bewusst nicht in der Datenbank aufgezeichnet
  (`_unrecorded_attributes`), weil die Liste die 16-KiB-Grenze für
  State-Attribute überschreitet. Für Karten, Templates und Automationen steht das
  Attribut weiterhin vollständig zur Verfügung; nur die History/Statistik
  speichert es nicht.
* Es werden keine Cookies, Logins oder Zugangsdaten benötigt.
* Inoffizielle Integration: Ändert Kaufland den Seitenaufbau, kann der Sensor
  vorübergehend nicht verfügbar sein (Log: „keine Angebotsdaten gefunden“).
