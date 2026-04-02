# Work Log: b05-training-train-input-landing-html-v10

## T1: Responsive CSS media query
Added @media (max-width: 768px) covering .features (flex-direction:column), nav (flex-wrap), .hero (padding/font), and body (overflow-x:hidden). Prevents horizontal scroll at 375px.

## T2: Fix #undefined anchor
Changed nav href="#undefined" to href="#about". Added id="about" to footer element.

## T3: Add #pricing section
Inserted <section id="pricing" class="pricing-section"> between features and contact with minimal copy. Nav href="#pricing" now resolves.

## T4: Fix XSS (innerHTML → textContent)
Replaced innerHTML template string with createElement('p') + textContent. User input is no longer injected as raw HTML.

## T5: Form validation
Added trim() to all three inputs. Added empty check before output. Displays error message via textContent with CSS class "error" on rejection.

## T6: Remove undefined variable
Removed console.log(submissionTimestamp). Variable was never defined; removal eliminates ReferenceError on submission.

## T7: Commit (pending)
All 6 fixes applied in single pass to index.html. No rework needed.
