# Deployment (GitHub Pages)

## Wichtig: Projekt liegt im Repo `LL`

Der Code liegt in `hamburg-local-hub/`. Die Workflows liegen deshalb im
Repo-Root unter `.github/workflows/hamburg-*.yml`.

**Achtung:** `hamburg-pages-deploy` und `hamburg-collect-and-deploy`
veröffentlichen den Build als **gesamte GitHub-Pages-Site des Repos `LL`**
(derzeit `…github.io/LL/`) und würden die bestehende Root-Site ersetzen.
Erst aktivieren, wenn das gewollt ist – oder das Projekt in ein eigenes Repo
`hamburg-local-hub` kopieren (sauberste URL: `….github.io/hamburg-local-hub/`).
Im eigenen Repo einfach `ASTRO_BASE` in den Workflows auf `/hamburg-local-hub/`
setzen und die `working-directory`-Pfade anpassen.

## Einmalige Einrichtung

1. Repo → **Settings → Pages → Build and deployment → Source: GitHub Actions**.
2. Branch `main` ist der produktive Zweig: Der Zeitplan (`*/15`) läuft nur dort.
   Auf Feature-Branches löst nur der manuelle Start (`workflow_dispatch`) aus.
3. Erste Aktivierung: PR-Workflow **„Hamburg Local Hub – Collect & Deploy“**
   manuell starten (optional mit `use_fixtures=true` zum gefahrlosen Testen).
   Dabei werden die echten Feeds abgerufen, `data/items.json` aktualisiert
   (Demo-Einträge werden beim ersten erfolgreichen Live-Abruf entfernt),
   die Seite gebaut und veröffentlicht.

## Workflows

| Workflow | Auslöser | Inhalt |
|---|---|---|
| `hamburg-collect-and-deploy.yml` | Zeitplan `*/15` + Push auf `main` (außer reine `data/`-Commits) + manuell | Fällige Feeds abrufen (bis zu 3 Versuche) → Datenbank bauen → **Daten-Audit** → Daten committen (nur bei Änderung, `[skip ci]`) → bauen → Pages-Deploy (nur auf `main`) |
| `hamburg-pages-deploy.yml` | manuell | Nur bauen + deployen (aktueller Datenstand, kein Abruf) |
| `hamburg-schedule-watchdog.yml` | Zeitplan `2,17,32,47` + manuell | Prüft, ob der Collect-Workflow in den letzten 18 Min. lief; sonst löst er ihn erneut aus (bis zu 3 Versuche) – fängt ausgefallene GitHub-Zeitpläne ab |
| `hamburg-tests.yml` | Push/PR auf Pfade + manuell | pytest + Schema-Check + Astro-Build |

Rechte: Die Collect-Workflows brauchen `contents: write` (Daten-Commit) und
`pages: write` + `id-token: write` (Deployment). Umlaufschutz: Der Daten-Commit
enthält `[skip ci]`, der Deploy passiert im selben Lauf – keine Endlosschleife.

**Automatische Veröffentlichung:** Der Collect-Workflow läuft (a) nach Zeitplan
alle 15 Minuten und (b) automatisch bei jedem Push auf `main` (z. B. nach einem
Merge) – in beiden Fällen werden fällige Feeds abgerufen und die Site neu
veröffentlicht. Reine Daten-Commits lösen keinen neuen Lauf aus
(`paths-ignore: hamburg-local-hub/data/**` + `[skip ci]`). Achtung: GitHub
plant Zeitpläne nur „best effort“ – ein Lauf kann sich verzögern oder ausfallen;
Push- und manuelle Starts sind davon nicht betroffen.

**Wiederholung bis zum Erfolg:** (1) Der Feed-Abruf im Collect-Workflow wird bei
Fehlern bis zu dreimal wiederholt (60 s Abstand). (2) Ein separater
Watchdog-Zeitplan (alle 5 Minuten; dichte Slots = mehr Chancen trotz verlorener Slots, der Lauf prüft nur das Alter und baut nichts) prüft das Alter des letzten Collect-Laufs
und löst ihn bei > 18 Minuten erneut aus (bis zu 3 Versuche). So bleibt die
Aktualisierung auch bestehen, wenn GitHub einen geplanten Lauf vergisst –
Restrisiko: Fallen beide Zeitpläne gleichzeitig länger aus, hilft nur der
manuelle Start.

## Base-Pfad

`ASTRO_BASE` (Repo-Workflow-Umgebung) steuert `astro.config.mjs`:
- Lokal: `/` (Standard)
- Repo `LL` als Site: `/LL/` (in den Workflows voreingestellt)
- Eigenes Repo: `/hamburg-local-hub/`

## Zusätzliches Unterverzeichnis: `/wuebbe/`

Die statische Wübbe-Seite liegt im Repo-Root unter `wuebbe/` und wird bei
jedem Pages-Deploy (beide Hamburg-Workflows) nach `dist/wuebbe/` kopiert,
sodass sie unter `…/LL/wuebbe/` erreichbar ist, während die Hamburg-Site
weiterhin `/LL/` belegt. Änderungen an `wuebbe/` einfach committen – der
nächste Deploy auf `main` übernimmt sie automatisch.

## Statisches Unterverzeichnis: `/crystal-frontier/`

Das statische Crystal-Frontier-Spiel (Phaser 3 + Vite) liegt im Repo-Root unter
`crystal-frontier/` (Quellen) und ist vorgebaut unter `crystal-frontier/dist/`
kommitted. Beide Pages-Workflows kopieren `dist/` bei jedem Deploy nach
`dist/crystal-frontier/`, sodass es unter `…/LL/crystal-frontier/` erreichbar ist,
während die Hamburg-Site weiterhin `/LL/` belegt. Nach Änderungen am Spiel:

```bash
cd crystal-frontier
npm run build   # regeneriert dist/
```

und `dist/` committen – der nächste Deploy übernimmt es automatisch.

## Kosten

Öffentliches Repo + GitHub Pages + freie Actions-Minuten für öffentliche Repos
halten die Zielkosten bei **0 €** der Basisinfrastruktur. Beachten: häufige
Zeitplan-Läufe sind in öffentlichen Repos kostenlos, sollten aber nicht durch
parallele manuelle Läufe vervielfacht werden (Concurrency guard ist gesetzt).

## Externe Absicherung gegen Scheduler-Ausfälle

GitHubs Zeitpläne können ausfallen (best effort) und der Chat-Scheduler lebt
nur mit der Session. Als vierte, infrastruktur-unabhängige Ebene kann ein
externer Cron (cron-job.org) den Collect per GitHub-API auslösen.
Schritt-für-Schritt-Anleitung (PL): siehe `EXTERNAL_CRON.md` in diesem Ordner.

## Rollback

Einfach den letzten guten Commit von `main` deployen (`hamburg-pages-deploy`
manuell) oder die Daten-Commits per Revert zurücknehmen und erneut laufen lassen.
