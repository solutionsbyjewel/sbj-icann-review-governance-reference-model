# SBJ Reference Model for ICANN Review Implementation and Effectiveness Governance

V1.1.2 — Official release | Solutions by Jewel, a global AI governance firm.
Jewel Darlington, Chief AI Governance Officer & Founder. [solutionsbyjewel.com](https://solutionsbyjewel.com/)

Independent reference model by Solutions by Jewel; not affiliated with or endorsed by ICANN. Supporting exhibit for the Review of Reviews Second Draft Report comment. Historical data reproduce ATRT3 assessments; synthetic examples are illustrative and establish no ICANN decisions, metrics, budgets or obligations.

## Three analytical layers

1. Historical assessments preserve wording, capitalization and punctuation, with page references. Missing categorical implementation assessment remains null.
2. Normalization uses the six authorized semantic categories. Qualified effectiveness remains distinct; insufficient information and not effective remain distinct. Three not-applicable records are excluded from effectiveness denominators. All 46 remain in the dataset.
3. The proposed SBJ evidence standard tests recorded approval-time outcome, measure and baseline, and accepted delivery criteria. All 46 historical records lack the structured evidence required by this model. Historical lifecycle states remain unassigned; zero real rows meet the confirmed-effective gate. This prospective test makes no determination about the correctness of ATRT3's assessments.

Provenance: published; derived-from-published-source (including deterministic SBJ tests); synthetic-illustrative; not recorded in source. Synthetic examples are excluded from historical statistics. See [data sources](DATA_SOURCES.md), [integrity register](reports/source-integrity-report.md), [validation](reports/validation.md), [annual report](reports/annual-report.md), [pilot CIP](reports/pilot-cip.md) and [traceability](reports/traceability.md).

## Reproduce

Install dependencies using `python -m pip install -r requirements.txt`. Run `python scripts/build.py` then `python -m unittest discover -s tests`. The generator fails before emitting outputs on unauthorized wording, missing records or mismatched category assignments. Open `dashboard/index.html` in a browser. The self-contained dashboard uses no external JavaScript and embeds data for offline review. The original data and expected ID assignments are separate fixtures.

C1–C7 coverage is documented in the traceability matrix. The source-integrity amendment retains all reported aggregate totals and reconciliation discrepancies without imputing an implementation rating. The published SBJ AI Decision Record v2.0 provides a conceptual reference for accountable decisions and reassessment.

## Executive decision support

The dashboard opens with a plain-language briefing and [SBJ Executive Decision Roadmap for ICANN Review Recommendations](reports/executive-decision-roadmap.html), adapted from the [published Executive AI Governance Decision Matrix](https://solutionsbyjewel.com/executive-ai-governance-decision-matrix) and informed by the published AI Decision Record v2.0. The four executive steps support C1–C7; implementation, measurement and reassessment follow the decision as applicable. The original matrix, historical data and executable controls remain unchanged. The roadmap is printable as a one-page browser document; a [one-page PDF](reports/executive-decision-roadmap.pdf) is included for Board reference.

## Visual identity

Dashboard colors are taken from the saved SBJ website source `index-sbj-final.html` (August 2026), including the ten CSS color tokens. Typography uses Instrument Serif, IBM Plex Sans and IBM Plex Mono with local fallback fonts. The text brand link avoids inventing or substituting a logo. Live production CSS and logo equivalence and external webfont loading remain unverified. The dashboard remains usable offline.

## Rights and release

Copyright 2026 Solutions by Jewel. All rights reserved for original SBJ material. Third-party rights remain with their respective holders. Executive approval is required before public release.
