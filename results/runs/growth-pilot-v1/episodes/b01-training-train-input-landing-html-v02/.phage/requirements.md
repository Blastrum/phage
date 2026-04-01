# Project Requirements: b01-training-train-input-landing-html-v02
- Type: benchmark
- Date: 2026-04-01

## Objective
Fix and improve a broken landing page for "Northstar" (productivity app for design teams). Apply variant knobs: brand=Northstar, audience=design teams, hero_term="plan clearly", edge_profile=emoji-input.

## Requirements
1. Fix all visual/layout bugs so the page renders correctly
2. Make the page fully responsive (mobile-friendly)
3. Fix the contact form to properly validate and sanitize user input
4. Ensure zero JavaScript console errors
5. Ensure all links are valid (no broken hrefs)
6. Rebrand from TaskFlow to Northstar
7. Retarget copy for design teams audience
8. Handle emoji input edge cases in form validation

## Constraints
- All changes must be in-place modifications (no new frameworks)
- Single index.html file output

## Deliverables
- Fixed index.html in the task output directory

## Rollback Plan
- Git revert to pre-fix commit
