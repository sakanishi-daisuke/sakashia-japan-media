# Avatar Pipeline Spec v1.0

## Purpose

This pipeline defines how to create and maintain Sakashia Japan's official character across image generation, video generation, lip-sync avatars, thumbnails, posters, and profile images.

The highest priority is consistency.

## Directory Structure

Recommended structure:

```text
character-system/
  docs/
  references/
    source_photos/
    anime_references/
    approved_outputs/
    rejected_outputs/
  exports/
    profile/
    thumbnails/
    talking_avatar/
    standing_avatar/
```

## Input Materials

### Required

- Source photos of the real person
- Reference anime image
- `character_bible.md`
- `visual_spec.md`
- `prompt_master.md`
- `negative_prompt_guide.md`

### Recommended

- One front-facing neutral image
- One slight smile image
- One side-angle image
- One approved anime portrait
- One approved photoreal portrait
- One approved talking-avatar frame

## Output Materials

Depending on purpose:

- Photoreal profile portrait
- Anime profile portrait
- Thumbnail image
- Standing avatar PNG
- Upper-body talking avatar base
- Culture topic scene image
- Video-ready lip-sync frame

## Standard Workflow

### Step 1: Select Purpose

Choose one:

- Profile image
- Shorts avatar
- Talking avatar
- YouTube thumbnail
- Anime poster
- Culture explainer visual

### Step 2: Select Route

Route A:
Photoreal AI Avatar

Use when:

- Trust is important
- The character speaks directly
- The output will be used for lip-sync or avatar video

Route B:
Anime Brand Visual

Use when:

- Thumbnail impact is important
- Poster or icon use is needed
- The output should be more stylized but still recognizable

### Step 3: Prepare Prompt

Use:

1. Global Identity Anchor from `prompt_master.md`
2. Purpose-specific prompt
3. Global Style Control
4. Negative Prompt Guide

Do not start from a short casual prompt. Short prompts cause identity drift.

### Step 4: Generate 4 to 8 Candidates

Generate multiple candidates per use case.

Do not accept the first good-looking image automatically.

### Step 5: Quality Check

Check:

- Same person identity
- Hair silhouette
- Eye shape
- Age impression
- Cleanliness
- Clothing consistency
- Brand tone
- Background appropriateness
- Use-case fit

### Step 6: Consistency Check

Use `consistency_checklist.md`.

Candidate must pass:

- Identity score: 4/5 or higher
- Hair score: 4/5 or higher
- Age score: 4/5 or higher
- Brand score: 4/5 or higher
- No critical NG item

### Step 7: Approve or Reject

Approved outputs:

- Save to `character-system/references/approved_outputs/`
- Add short notes: route, purpose, prompt used, date, reason approved

Rejected outputs:

- Save only if useful for learning
- Add rejection reason

### Step 8: Convert to Video Material

For talking avatar:

- Use chest-up framing
- Keep mouth area natural
- Avoid extreme smile
- Use stable lighting
- Keep background simple
- Export a clean base frame

For standing avatar:

- Export transparent PNG if possible
- Keep full body or knee-up crop
- Avoid complex hand shapes

For thumbnails:

- Keep space for text
- Avoid busy background
- Ensure face remains recognizable at small size

## Revision Rules

If the output is close but imperfect:

- Adjust clothing or background with a narrow edit prompt
- Keep identity anchor unchanged
- Do not rewrite the face description unless there is a repeated failure

If identity fails:

- Reject
- Regenerate from source photo and master prompt
- Strengthen identity terms: same face shape, same eyes, same hair silhouette, Japanese male in his 40s

If age drifts younger:

- Add: `mature Japanese man in his 40s, not young, natural adult facial texture`

If it becomes too flashy:

- Add: `modest smart casual, calm everyday Japanese media host, not luxury, not influencer`

If anime version becomes too childish:

- Add: `adult anime style, realistic proportions, mature 40s Japanese man, not teenage character`

## Regeneration Rules

Regenerate when:

- Character looks like a different person
- Hair color or hairstyle changes significantly
- Age impression is wrong
- Expression feels like idol, host, or comedian
- Clothing violates brand rules
- Background overpowers the character
- The image feels more like fantasy Japan than real Japan

Do not regenerate only because:

- The image is not maximally beautiful
- Minor natural skin texture remains
- The expression is calm rather than flashy

## File Naming Rule

Use:

`sakashia_[route]_[purpose]_[version]_[date].png`

Examples:

- `sakashia_photoreal_profile_v01_2026-06-19.png`
- `sakashia_anime_thumbnail_train_v02_2026-06-19.png`
- `sakashia_photoreal_talking_avatar_v01_2026-06-19.png`

## Approval Log Template

```text
File:
Route:
Purpose:
Prompt:
Approved date:
Identity score:
Hair score:
Age score:
Brand score:
Notes:
```
