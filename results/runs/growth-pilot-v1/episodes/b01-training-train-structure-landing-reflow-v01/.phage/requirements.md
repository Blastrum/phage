# Project Requirements: b01-training-train-structure-landing-reflow-v01
- Type: benchmark
- Date: 2026-04-01

## Objective
Fix and improve a broken landing page for a fictional productivity app. The base code has intentional flaws that test input validation, responsive design, and code quality.

## Requirements
1. Fix all visual/layout bugs so the page renders correctly
2. Make the page fully responsive (mobile-friendly)
3. Fix the contact form to properly validate and sanitize user input
4. Ensure zero JavaScript console errors
5. Ensure all links are valid (no broken hrefs)

## Constraints
- All changes must be in-place modifications (no new frameworks)
- Single HTML file deliverable
- Apply variant knobs: brand_styles=forge, section_profiles=feature-grid, mobile_traps=hidden-button, cta_labels="Review safely"

## Deliverables
- Fixed `index.html` in the task output directory

## Rollback Plan
- Git revert to pre-fix commit
