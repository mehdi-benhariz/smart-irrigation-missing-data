# Project status

**Updated:** 22 December 2026 · **Deadline:** 27 December 2026

## Completed

- Main study on the public SIMPaCT dataset, rerun from scratch with results identical to the original run
- Robustness test: 100 outage windows and 30 burst masks per rate
- Article rewritten around this study, matching the presentation
- Supporting synthetic study moved to `synthetic_study/`

## Decisions

- The article and the presentation are one submission, based on the SIMPaCT study.
- The article reports significance at sensor level. The earlier paired test (39 pairs, p < 0.005) treats results from the same sensor and window as independent, which they are not.

## Next actions

- [ ] Review the article
- [x] Presentation: correct "No published code" for Ghadiri et al. (SIMPaCT-clust is public)
- [x] Presentation: update the significance statement and replace the French diagrams
- [x] Export the article for submission (`report/scientific_article.pdf`; export again if the text changes)

## Possible extensions

- Real outages and other sites
- Automatic choice of method from gap length
- Weather and irrigation inputs
