#!/usr/bin/env python3
"""Contrôle des conventions Git communes (GitLab, GitHub, Azure DevOps).

Sous-commandes, appelées par les hooks de `.pre-commit-config.yaml` :
- `commit-msg <fichier>` : la 1re ligne du message suit Conventional Commits,
  `type(scope): description (#ticket)` (ticket facultatif, `AB#<n>` toléré pour Azure DevOps ;
  numéro ≥ 1 sans zéro initial, toute référence mal formée de l'en-tête est rejetée) ;
- `branch` : la branche courante suit `{type}/{ticket}-{slug}` ; les branches permanentes
  (`main`, `master`, `develop`, `preprod`) et un HEAD détaché sont acceptés.

Bibliothèque standard uniquement : aucune dépendance à installer.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

COMMIT_TYPES = (
    "feat",
    "fix",
    "docs",
    "style",
    "refactor",
    "perf",
    "test",
    "build",
    "ci",
    "chore",
    "revert",
)
BRANCH_TYPES = ("feat", "fix", "docs", "refactor", "test", "chore", "hotfix")
PERMANENT_BRANCHES = ("main", "master", "develop", "preprod")
SLUG_MAX = 40

COMMIT_RE = re.compile(r"^(" + "|".join(COMMIT_TYPES) + r")(\([a-z0-9-]+\))?!?: .+$")
# Numéro de ticket : entier ≥ 1, sans zéro initial.
TICKET_NUMBER = r"[1-9][0-9]*"
# Ticket final facultatif ; toute référence esquissée (`(#…` ou `(AB#…`), où qu'elle soit dans
# l'en-tête, doit être bien formée.
TICKET_ATTEMPT_RE = re.compile(r"\((?:#|AB#)[^()]*\)?")
TICKET_WELL_FORMED_RE = re.compile(r"\((?:#|AB#)" + TICKET_NUMBER + r"\)")
TICKET_FINAL_ATTEMPT_RE = re.compile(r"\((?:#|AB#)[^()]*\)?\s*$")
TICKET_RE = re.compile(r" \((?:#|AB#)" + TICKET_NUMBER + r"\)$")
BRANCH_RE = re.compile(
    r"^("
    + "|".join(BRANCH_TYPES)
    + r")/(?P<ticket>"
    + TICKET_NUMBER
    + r")-(?P<slug>[a-z0-9]+(-[a-z0-9]+)*)$"
)
# Messages produits par Git lui-même (merge, revert, autosquash, fixup=amend/reword) : acceptés tels quels.
GIT_GENERATED_PREFIXES = (
    "Merge ",
    'Revert "',
    "fixup! ",
    "squash! ",
    "amend! ",
    "reword! ",
)

COMMIT_EXAMPLE = "feat(cli): ajoute le questionnaire init (#42)"
BRANCH_EXAMPLE = "feat/42-questionnaire-init"


def _first_line(message: str) -> str:
    for line in message.splitlines():
        if line.startswith("#"):
            continue  # commentaires ajoutés par Git dans l'éditeur
        if line.strip():
            return line.rstrip()
    return ""


def check_commit_message(message: str) -> str | None:
    """Renvoie `None` si le message est conforme, sinon la raison du rejet."""
    subject = _first_line(message)
    if not subject:
        return "message de commit vide"
    if subject.startswith(GIT_GENERATED_PREFIXES):
        return None
    if COMMIT_RE.match(subject):
        malformed = [
            ref
            for ref in TICKET_ATTEMPT_RE.findall(subject)
            if not TICKET_WELL_FORMED_RE.fullmatch(ref)
        ]
        if malformed or (
            TICKET_FINAL_ATTEMPT_RE.search(subject) and not TICKET_RE.search(subject)
        ):
            return (
                f"« {subject} » : référence de ticket mal formée, attendu ` (#<n>)` ou ` (AB#<n>)` "
                "(n ≥ 1, sans zéro initial)"
            )
        return None
    return (
        f"« {subject} » ne suit pas `type(scope): description (#ticket)` ; "
        f"types autorisés : {', '.join(COMMIT_TYPES)}"
    )


def check_branch(name: str) -> str | None:
    """Renvoie `None` si le nom de branche est conforme, sinon la raison du rejet."""
    if name in ("", "HEAD") or name in PERMANENT_BRANCHES:
        return None
    match = BRANCH_RE.fullmatch(name)
    if not match:
        return (
            f"« {name} » ne suit pas `{{type}}/{{ticket}}-{{slug}}` "
            f"(slug en kebab-case minuscule) ; types autorisés : {', '.join(BRANCH_TYPES)}"
        )
    if len(match.group("slug")) > SLUG_MAX:
        return f"« {name} » : slug de plus de {SLUG_MAX} caractères"
    return None


def _current_branch() -> str:
    result = subprocess.run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() if result.returncode == 0 else ""


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == "commit-msg":
        message = Path(argv[1]).read_text(encoding="utf-8-sig", errors="replace")
        error = check_commit_message(message)
        example = COMMIT_EXAMPLE
    elif argv and argv[0] == "branch":
        error = check_branch(_current_branch())
        example = BRANCH_EXAMPLE
    else:
        print(
            "usage : check_git_conventions.py commit-msg <fichier> | branch",
            file=sys.stderr,
        )
        return 2
    if error is None:
        return 0
    print(f"Convention Git non respectée : {error}.", file=sys.stderr)
    print(f"Exemple valide : {example}", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
