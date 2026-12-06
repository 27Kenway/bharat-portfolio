---
name: light_mode_project_detail_analysis
description: Analysis of light mode fixes needed for project_detail.html
metadata:
  type: project
---

## Analysis: project_detail.html Light Mode Fixes

### Current State
`project_detail.html` extends `base.html`, so the light mode CSS rules already applied to `base.html` (lines 113-259) should cascade downward. However, the project-specific classes need verification:

### Elements Requiring Fixes (same patterns as home.html)

1. **`.text-white` on glass cards** (lines 89, 108, 140, 153, 166, 172, 177, 200)
   - Problem: `text-white` renders as white-on-white on light mode glass cards
   - Fix: `body:not(.dark) .text-white → #020617` (already in base.html)

2. **`.bg-dark-950/50` background variants** (lines 88, 107, 148, 161, 190, 223)
   - Problem: Dark opacity backgrounds fade invisible in light mode
   - Fix: `body:not(.dark) .bg-dark-950/50 → #ffffff with #cbd5e1 border` (already in base.html)

3. **`.bg-white/50` background** (lines 83, 223)
   - Problem: White with 50% opacity can lose contrast
   - Fix: Same as dark-950/50 override pattern

4. **`.form-input`** - Not directly used in project_detail.html (contact form is on home.html), but the same `.form-input` rules from base.html would apply if form elements were present

### Already Applied in base.html (verified)
- `body:not(.dark) .text-white → #020617` (line 205-207)
- `body:not(.dark) .text-primary-400, .text-primary-300 → #0284c7` (line 217-220)
- `body:not(.dark) .bg-dark-950/50, .bg-dark-900/50, .bg-white/5 → #ffffff with #cbd5e1 borders` (line 223-230)
- `body:not(.dark) .form-input → white bg + #cbd5e1 border + #0f172a text` (line 238-242)
- `body:not(.dark) .btn-secondary → white bg with dark text` (line 249-253)
- `body:not(.dark) .btn-primary exclusion to keep gradient text white` (line 210-214)

### Verification Status
The base.html fixes should cover project_detail.html since it extends base.html and the `dark` class toggling mechanism is shared. However, direct measurement against the user's two reported issues is recommended:

**Issue 1 - Contact Form Visibility**: The contact form is on home.html, not project_detail.html. The `.form-input` overrides in base.html already fix input visibility.

**Issue 2 - Professional Summary Keywords**: The Professional Summary is on home.html. The `.text-white → #020617` override in base.html already fixes keyword visibility.

### Recommendation
Since both home.html and project_detail.html share the same Tailwind class patterns (`bg-dark-950/50`, `text-white`, `glass` components), and the base.html CSS rules already target `body:not(.dark)` broadly, the fixes should apply to both pages. No additional project-specific CSS is needed in project_detail.html beyond what's already in base.html.

However, if the user reports specific issues on project_detail.html that aren't resolved, the same override patterns can be added project-specifically, following the exact structure from base.html lines 204-258.
