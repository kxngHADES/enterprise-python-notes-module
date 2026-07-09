# Unnecessary Resources — Before vs After

## Files

- `before.html` — loads EVERY script on EVERY page (440 KB total)
- `after.html` — loads only what's needed per page (90 KB total)

## What to observe

**Before:** Chart library, calendar, chat, uploader — all loaded on the
dashboard page that needs none of them. CSS uses `@import` which forces
sequential loading.

**After:** Only core CSS/JS + page-specific resources. CSS uses `<link>`
tags for parallel loading. ~5x less bandwidth.

## Key takeaway

Load only what the current page needs. Use template blocks to inject
page-specific JS/CSS. Always use `<link>` instead of `@import` to
allow parallel loading.
