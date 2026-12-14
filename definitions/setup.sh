#!/usr/bin/env bash
# Installiert die OpenCode-Definitionen aus diesem Verzeichnis in ein Projekt.
#
# Aufruf:
#   ./setup.sh                       installiert in das aktuelle Verzeichnis
#   ./setup.sh /pfad/zum/projekt     installiert in das angegebene Projekt
#
# Optionen:
#   --wissen   legt zusätzlich das OKF-Wissensdatenbank-Gerüst in <projekt>/wissen/ an
#   --global   installiert die Subagenten nach ~/.config/opencode/agents/
#              und die Skill-Snapshots nach ~/.agents/skills/
#   --force    überschreibt vorhandene Dateien (sonst: vorhandene bleiben unangetastet)
#   --no-qmd   richtet QMD nicht ein (Konfiguration/Skill werden trotzdem verteilt)
#   --no-graphify  baut den Code-Graphen (Graphify) nicht (Skill wird trotzdem verteilt)
#
# QMD (Wissenssuche) wird am Ende eingerichtet, sofern verfügbar. Die Installation
# ist best-effort: Ohne Node >= 22/npm/bun bleibt das Setup erfolgreich, die Suche
# nutzt dann den `rg`-Fallback. QMD_SKIP=1 entspricht --no-qmd, QMD_SKIP_EMBED=1
# überspringt nur die Embeddings.
#
# Der Code-Graph (Graphify) wird nach QMD best-effort gebaut, wenn er fehlt.
# GRAPHIFY_SKIP=1 entspricht --no-graphify.
#
# Selbstkopien werden erkannt und übersprungen („Quelle = Ziel"). Im Dev-Repo
# (Ziel = Elternverzeichnis dieses Verzeichnisses) frischt der Lauf nur die
# vorhandenen Spiegel auf; Abschnitte 4b/5/10 entfallen dort (die Quelle liegt
# bereits unter definitions/, ein zweites app/ würde die Root-Suite brechen).
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
TARGET="$(pwd -P)"
FORCE=0
GLOBAL=0
WISSEN=0
QMD_SKIP="${QMD_SKIP:-0}"
GRAPHIFY_SKIP="${GRAPHIFY_SKIP:-0}"

for arg in "$@"; do
  case "$arg" in
    --force)  FORCE=1 ;;
    --global) GLOBAL=1 ;;
    --wissen) WISSEN=1 ;;
    --no-qmd) QMD_SKIP=1 ;;
    --no-graphify) GRAPHIFY_SKIP=1 ;;
    -*) echo "Unbekannte Option: $arg" >&2; exit 1 ;;
    *)  TARGET="$arg" ;;
  esac
done

mkdir -p "$TARGET"
TARGET="$(cd "$TARGET" && pwd -P)"

# Im Dev-Repo liegt das Ziel eine Ebene über den Definitions (TARGET = SRC/..).
# Dort ist die Quelle bereits im Projekt vorhanden: ein Kopieren würde nur ein
# zweites app/ neben definitions/app/ erzeugen (doppelte Testmodul-Basisnamen)
# und definitions/ in sich selbst spiegeln. Abschnitte 4b/5/10 werden daher
# übersprungen; 1–4 frischen die Projektspiegel auf.
DEV_REPO=0
if [ "$(cd "$SRC/.." && pwd -P)" = "$TARGET" ]; then
  DEV_REPO=1
fi

ist_selbe_datei() {  # $1 = Quelle, $2 = Ziel (Ziel darf fehlen)
  [ "$1" -ef "$2" ] 2>/dev/null
}

install_file() {  # $1 = Quelle, $2 = Ziel
  if ist_selbe_datei "$1" "$2"; then
    echo "  übersprungen (Quelle = Ziel): $2"
    return
  fi
  if [ -e "$2" ] && [ "$FORCE" -eq 0 ]; then
    echo "  übersprungen (vorhanden): $2"
    return
  fi
  mkdir -p "$(dirname "$2")"
  cp "$1" "$2"
  echo "  installiert: $2"
}

copy_tree() {  # $1 = Quellverzeichnis, $2 = Zielverzeichnis (ohne __pycache__/.pytest_cache/*.pyc)
  if ist_selbe_datei "$1" "$2"; then
    echo "  übersprungen (Quelle = Ziel): $2"
    return
  fi
  mkdir -p "$2"
  find "$1" -type d ! -name '__pycache__' ! -name '.pytest_cache' ! -path '*/.pytest_cache/*' -print0 |
    while IFS= read -r -d '' verzeichnis; do
      mkdir -p "$2${verzeichnis#"$1"}"
    done
  find "$1" -type f ! -path '*/__pycache__/*' ! -path '*/.pytest_cache/*' ! -name '*.pyc' -print0 |
    while IFS= read -r -d '' datei; do
      ziel="$2${datei#"$1"}"
      mkdir -p "$(dirname "$ziel")"
      cp "$datei" "$ziel"
    done
}

# Session-Laufzeitdateien (A52): Die Muster werden als markierter Block in die
# Ziel-.gitignore geschrieben. Der Block ist über seine Marker auffindbar, so
# dass --force ausschließlich diesen Block neu schreibt und alles außerhalb
# byte-identisch bleibt. Ohne --force wird ein vorhandener Block nicht angerührt.
GITIGNORE_SESSION_BEGIN="# Session-Laufzeitdateien (verwaltet von setup.sh)"
GITIGNORE_SESSION_END="# Ende Session-Laufzeitdateien"
GITIGNORE_SESSION_MUSTER=(
  'wissen/sessions/*.json'
  'wissen/sessions/**/*.lock'
  'wissen/sessions/postfach/'
  'wissen/aufgaben/.sperren/'
)

zeilenende_sichern() {  # $1 = Datei: ergänzt einen fehlenden Zeilenumbruch am Ende
  # Sonst klebt der nächste Anhang an der letzten Zeile (z. B. "dist/# Session-…").
  if [ -s "$1" ] && [ -n "$(tail -c 1 "$1")" ]; then
    printf '\n' >> "$1"
  fi
}

gitignore_session_pflegen() {  # $1 = .gitignore des Zielprojekts
  local datei="$1" tmp zeile
  local fehlend=()
  [ -e "$datei" ] || : > "$datei"

  if grep -qxF "$GITIGNORE_SESSION_BEGIN" "$datei" &&
     grep -qxF "$GITIGNORE_SESSION_END" "$datei"; then
    if [ "$FORCE" -eq 0 ]; then
      echo "  übersprungen (vorhanden): Session-Ignore-Block in .gitignore"
      return
    fi
    tmp="$(mktemp)"
    awk -v b="$GITIGNORE_SESSION_BEGIN" -v e="$GITIGNORE_SESSION_END" '
      $0 == b { im_block = 1; next }
      $0 == e { im_block = 0; next }
      !im_block
    ' "$datei" > "$tmp"
    cat "$tmp" > "$datei"  # Inhalt ersetzen, Rechte/Inode der Datei erhalten
    rm -f "$tmp"
  fi

  # Nur fehlende Muster ergänzen (zeilenweise exakt, keine Duplikate).
  for zeile in "${GITIGNORE_SESSION_MUSTER[@]}"; do
    grep -qxF "$zeile" "$datei" || fehlend+=("$zeile")
  done
  if [ "${#fehlend[@]}" -eq 0 ]; then
    return
  fi

  zeilenende_sichern "$datei"
  # Trennende Leerzeile vor dem Block, außer die Datei ist leer oder endet schon leer.
  if [ -s "$datei" ] && [ -n "$(tail -n 1 "$datei")" ]; then
    printf '\n' >> "$datei"
  fi
  {
    printf '%s\n' "$GITIGNORE_SESSION_BEGIN"
    printf '%s\n' "${fehlend[@]}"
    printf '%s\n' "$GITIGNORE_SESSION_END"
  } >> "$datei"
  echo "  Session-Ignore-Muster zu .gitignore hinzugefügt"
}

echo "→ Zielprojekt: $TARGET"

echo "1) Projektregeln (AGENTS.md)"
install_file "$SRC/AGENTS.md" "$TARGET/AGENTS.md"

echo "1b) Regel-Details (docs/agents/)"
# Detail-Dokumente der 3-Schichten-Struktur (A59): Quelle ist definitions/docs/agents/,
# jedes Dokument wird einzeln verteilt (Bestandsschutz wie bei AGENTS.md).
for f in "$SRC"/docs/agents/*.md; do
  [ -e "$f" ] || continue
  install_file "$f" "$TARGET/docs/agents/$(basename "$f")"
done

echo "2) Subagenten (.opencode/agents/)"
for f in "$SRC"/agents/*.md; do
  install_file "$f" "$TARGET/.opencode/agents/$(basename "$f")"
done

echo "3) Projekt-Konfiguration (opencode.jsonc)"
install_file "$SRC/opencode.jsonc" "$TARGET/opencode.jsonc"

echo "4) Werkzeuge (tools/)"
if [ -d "$SRC/tools" ]; then
  for f in "$SRC"/tools/*; do
    [ -e "$f" ] || continue
    name="$(basename "$f")"
    case "$name" in
      __pycache__|.pytest_cache) continue ;;
    esac
    if [ -d "$f" ]; then
      if [ -e "$TARGET/tools/$name" ] && [ "$FORCE" -eq 0 ]; then
        echo "  übersprungen (vorhanden): tools/$name"
      else
        copy_tree "$f" "$TARGET/tools/$name"
        echo "  installiert: tools/$name"
      fi
    else
      install_file "$f" "$TARGET/tools/$name"
    fi
  done
  if ! grep -q '^config\.json$' "$TARGET/.gitignore" 2>/dev/null; then
    [ -e "$TARGET/.gitignore" ] || : > "$TARGET/.gitignore"
    zeilenende_sichern "$TARGET/.gitignore"
    echo "config.json" >> "$TARGET/.gitignore"
    echo "  config.json zu .gitignore hinzugefügt"
  fi
  gitignore_session_pflegen "$TARGET/.gitignore"
fi

echo "4a) Git-Hooks (Commit-Barriere)"
# Der pre-commit-Hook liegt unter .git/hooks (nicht versioniert) und wird
# deshalb bei jedem Setup aus definitions/git-hooks/ installiert. Ein fremder
# Hook ohne unsere Kennung bleibt unangetastet; ein vorhandener Hook von uns
# wird aktualisiert (idempotent).
if [ ! -f "$SRC/git-hooks/pre-commit" ]; then
  echo "  übersprungen (keine Hook-Quelle): git-hooks/pre-commit"
elif ! git -C "$TARGET" rev-parse --git-dir >/dev/null 2>&1; then
  echo "  übersprungen (kein Git-Repository): .git/hooks/pre-commit"
else
  HOOKS_DIR="$(git -C "$TARGET" rev-parse --path-format=absolute --git-path hooks 2>/dev/null \
    || git -C "$TARGET" rev-parse --git-path hooks 2>/dev/null \
    || echo "")"
  if [ -z "$HOOKS_DIR" ]; then
    echo "  übersprungen (Hook-Verzeichnis nicht ermittelbar): .git/hooks/pre-commit"
  else
    mkdir -p "$HOOKS_DIR"
    HOOK_ZIEL="$HOOKS_DIR/pre-commit"
    if [ -e "$HOOK_ZIEL" ] && ! grep -q "A51/P4" "$HOOK_ZIEL" 2>/dev/null; then
      echo "  übersprungen (fremder Hook): .git/hooks/pre-commit"
    else
      cp "$SRC/git-hooks/pre-commit" "$HOOK_ZIEL"
      chmod +x "$HOOK_ZIEL"
      echo "  installiert: .git/hooks/pre-commit"
    fi
  fi
fi

echo "4b) Projektvorlagen (definitions/)"
# tools/neues_projekt.py setzt wissen/ auf definitions/wissen-vorlage/ zurück und
# verweist im Erfolgstext auf definitions/verify.sh — beides muss im Ziel vorliegen.
if [ "$DEV_REPO" -eq 1 ]; then
  echo "  übersprungen (Quelle = Ziel): definitions/ (Dev-Repo)"
else
  install_file "$SRC/verify.sh" "$TARGET/definitions/verify.sh"
  if [ -e "$TARGET/definitions/wissen-vorlage" ] && [ "$FORCE" -eq 0 ]; then
    echo "  übersprungen (vorhanden): definitions/wissen-vorlage"
  else
    copy_tree "$SRC/wissen-vorlage" "$TARGET/definitions/wissen-vorlage"
    echo "  installiert: definitions/wissen-vorlage"
  fi
fi

echo "4c) Projekt-Skills (.opencode/skills/)"
if [ "$TARGET" = "$SRC" ]; then
  echo "  übersprungen (Quelle = Ziel): .opencode/skills/"
else
  for d in "$SRC"/skills/*/; do
    [ -d "$d" ] || continue
    d="${d%/}"
    name="$(basename "$d")"
    if [ -e "$TARGET/.opencode/skills/$name" ] && [ "$FORCE" -eq 0 ]; then
      echo "  übersprungen (vorhanden): .opencode/skills/$name"
    else
      copy_tree "$d" "$TARGET/.opencode/skills/$name"
      echo "  installiert: .opencode/skills/$name"
    fi
  done
fi

if [ "$WISSEN" -eq 1 ]; then
  echo "5) OKF-Wissensdatenbank (wissen/)"
  if [ "$DEV_REPO" -eq 1 ]; then
    echo "  übersprungen (Quelle = Ziel): wissen/ (Dev-Repo)"
  elif [ -e "$TARGET/wissen/index.md" ] && [ "$FORCE" -eq 0 ]; then
    echo "  übersprungen (vorhanden): $TARGET/wissen/"
  else
    mkdir -p "$TARGET/wissen"
    cp -r "$SRC/wissen-vorlage/." "$TARGET/wissen/"
    echo "  installiert: $TARGET/wissen/"
  fi
fi

if [ "$GLOBAL" -eq 1 ]; then
  echo "6) Global: Subagenten (~/.config/opencode/agents/)"
  for f in "$SRC"/agents/*.md; do
    install_file "$f" "$HOME/.config/opencode/agents/$(basename "$f")"
  done

  echo "7) Global: Skill-Snapshots (~/.agents/skills/)"
  for d in "$SRC"/skills/*/; do
    name="$(basename "$d")"
    if [ -e "$HOME/.agents/skills/$name" ] && [ "$FORCE" -eq 0 ]; then
      echo "  übersprungen (vorhanden): $name"
    else
      mkdir -p "$HOME/.agents/skills"
      cp -r "$d" "$HOME/.agents/skills/$name"
      echo "  installiert: $name"
    fi
  done

  echo "8) Global: Wichtige Skills & Browser (npx/curl)"
  # Fremdcode: OKF-Skill okf-knowledge-base aus dem Repo inkeep/open-knowledge-skills
  # (npx-CLI „skills"). Zweck: fehlende globale Skills nachrüsten; Security-Check siehe skills.sh.
  if command -v npx >/dev/null 2>&1; then
    ( cd "$HOME" && npx skills add https://github.com/inkeep/open-knowledge-skills --skill okf-knowledge-base ) \
      || echo "  Warnung: okf-knowledge-base konnte nicht installiert werden"
  else
    echo "  Warnung: npx nicht gefunden – okf-knowledge-base übersprungen"
  fi

  if command -v moli >/dev/null 2>&1; then
    echo "  übersprungen (vorhanden): moli"
  else
    # Moli-Installer nur geprüft ausführen: feste Version v1.1.24, SHA256 gegen
    # den Release-Digest (Quelle: GitHub lexmount/moli, Release v1.1.24).
    MOLI_INSTALLER_URL="https://github.com/lexmount/moli/releases/download/v1.1.24/moli-installer.sh"
    MOLI_INSTALLER_SHA256="37fdd1d9c3e15ca5780c30a5792afd94c8cf26dc6d71c9274231bdc2fc062969"
    installer="$(mktemp)"
    if ! curl --proto '=https' --tlsv1.2 -fsSL -o "$installer" "$MOLI_INSTALLER_URL"; then
      rm -f "$installer"
      echo "  Warnung: moli konnte nicht installiert werden"
    else
      checksumme_ist="$(sha256sum "$installer" | awk '{print $1}')"
      if [ "$checksumme_ist" != "$MOLI_INSTALLER_SHA256" ]; then
        rm -f "$installer"
        echo "  Fehler: Checksumme des moli-Installers weicht ab (erwartet $MOLI_INSTALLER_SHA256, ist $checksumme_ist)" >&2
        exit 1
      fi
      if ! sh "$installer"; then
        echo "  Warnung: moli konnte nicht installiert werden"
      fi
      rm -f "$installer"
    fi
  fi
fi

echo "9) Dev-Abhängigkeiten (pytest)"
if python3 -m pytest --version >/dev/null 2>&1; then
  echo "  übersprungen (vorhanden): pytest"
else
  python3 -m pip install --quiet pytest && echo "  installiert: pytest" || echo "  Warnung: pytest konnte nicht installiert werden"
fi

echo "10) App (app/)"
if [ "$DEV_REPO" -eq 1 ]; then
  echo "  übersprungen (Quelle = Ziel): app/ (Dev-Repo)"
elif [ -d "$SRC/app" ]; then
  for f in "$SRC"/app/*; do
    [ -e "$f" ] || continue
    name="$(basename "$f")"
    case "$name" in
      __pycache__|.pytest_cache) continue ;;
    esac
    if [ -d "$f" ]; then
      if [ -e "$TARGET/app/$name" ] && [ "$FORCE" -eq 0 ]; then
        echo "  übersprungen (vorhanden): app/$name"
      else
        copy_tree "$f" "$TARGET/app/$name"
        echo "  installiert: app/$name"
      fi
    else
      install_file "$f" "$TARGET/app/$name"
    fi
  done
fi

echo "11) Wissenssuche (QMD)"
if [ "$TARGET" = "$SRC" ]; then
  echo "  übersprungen (Quelle = Ziel): QMD-Einrichtung"
elif [ "$QMD_SKIP" -eq 1 ]; then
  echo "  übersprungen (--no-qmd / QMD_SKIP=1)"
elif [ -f "$SRC/tools/qmd_setup.sh" ]; then
  bash "$SRC/tools/qmd_setup.sh" "$TARGET" || echo "  Warnung: QMD-Einrichtung unvollständig"
else
  echo "  Warnung: tools/qmd_setup.sh fehlt — QMD nicht eingerichtet"
fi

echo "12) Code-Graph (Graphify)"
if [ "$GRAPHIFY_SKIP" -eq 1 ]; then
  echo "  übersprungen (--no-graphify / GRAPHIFY_SKIP=1)"
elif [ -f "$SRC/tools/graphify_setup.sh" ]; then
  bash "$SRC/tools/graphify_setup.sh" "$TARGET" || echo "  Warnung: Code-Graph unvollständig"
else
  echo "  Warnung: tools/graphify_setup.sh fehlt — Code-Graph nicht eingerichtet"
fi

echo "✓ Fertig."
