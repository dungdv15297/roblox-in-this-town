---
name: roblox-in-this-town
description: Make, revise or review narrated vertical Roblox story shorts, including “In this town” videos, Shorts and TikTok. Use Roblox Studio, verified R6 characters, wide player-camera framing, native Full HD the supplied voiceover, and music and effects from the audio libraries.
---

# Roblox story shorts ("In this town, ...")

## Mandatory production rules

For all story video work, including previews, revisions and delegated tasks, read [production.md](references/production.md) first. Follow its checks even when an older project, template, style menu or TOOLS.md suggests shortcuts. For questions or script-only work use just the relevant references. Never represent a test or an unchecked export as a finished video.

- **Make every story and finished short loop seamlessly.** Write the final spoken line to lead directly into the opening hook (see references/story.md). Use The NPC Infection V2 as the default visual reference. Dive from high above to a character demonstrating the premise. Vary the viewpoint on story beats throughout the short. Rise from a low angle along a visible route back to the same opening character and framing. Follow the V2 staging and loop checks in references/production.md. Join the last shot, sound and captions to the first and review repeated playback per references/production.md.
- **Use the supplied voice and audio libraries.** Locate the original voiceover before timing scenes. Randomly select one track from `assets/bg_music` per production unless the user specifies a track. Lock that choice in the inputs report for every preview, revision and export. Audition `assets/sfx` and use effects that match visible actions or story beats. Default to 1.1× voice with proportional pitch rise and 1.2× music tempo with pitch preserved. Time all beats to the retimed voice. No automatic TTS, generated score or voice-only substitution.
- **Film in Roblox Studio.** Real R6 Humanoids and six working Motor6D joints per character, including extras. No Part-only puppets, 2D substitutes or offline rerenders.
- **Wide player camera like Four Steps Left HD.** After the opening descent, use 69° vertical FOV, 12–15 studs away, 8–10 above local ground, pitch down 15–30°. Show bodies, surroundings and relevant NPCs. Reserve tight shots for brief beats. Measure the whole plan.
- **Native portrait Full HD.** ActualResolution, 1088×1920 Studio capture, trim 4 px per side for 1080×1920 at 30 fps. Verify the original video_capture file. Never upscale. The same standard applies to each preview.
- **Required checks in order:** run scripts/check.py inputs, scripts/measure.luau in Studio, check.py plan, a short Studio probe, check.py preflight on the probe and each real take, then check.py final per export. Inspect actual frames and audio too. Save reports. On failure fix, retest, or report the specific blocker. No silent downgrade. Only an explicit user instruction changes the corresponding requirement.

## Principles
1. **The story is king.** Hits share a production baseline (`references/viral_patterns.md`); the story decides. Protect the baseline, help
   sharpen the story, never replace the user's idea with your own.
2. **The voice is the clock.** Script -> voice -> word times -> every event anchored to a spoken word.
3. **Places, not shots, and places full of their people.** Few places, revisited; each place has the people who belong there; cut only for a
   reason. The tested default camera travels through a place like a player camera (wide lens, above head height); other camera styles are
   in `references/styles.md`.
4. **Look before you show.** Stills of every camera position, the first 3 s as a 0.25 s strip, faces at full size. The camera inside a tree,
   a wall or a person, and faces turned away from the camera (profile, backs of heads), are the most common failures.
5. **One place first.** Build and render place 1 (5-15 s), get the user's yes, then the rest. Change one thing at a time.
6. **Readable beats busy, and surprising beats flat.** In every style the viewer must see at once who, where and what happens. Within that,
   stage each sentence as boldly as it allows: bigger, funnier, stranger (`references/directing.md`). Never add story the script does not
   have. Random extras, effects and cuts that serve nothing made the author's test videos worse.
7. **Never upload images to Roblox without the user's consent, never use other creators' images, characters, scripts or videos.**

## Creative choices within the production rules
Keep these three layers apart, also when you talk to the user:
1. **Technical foundation - always.** How Roblox Studio, rendering, voice and assembly break, and the fixes (`troubleshooting.md`, `pipeline.md`).
   This is not taste: a flickering body, a camera inside a wall or captions out of sync are broken in every style.
2. **Measured baseline - the default.** What viral shorts of this kind had in common in November 2026 (`viral_patterns.md`): a readable face
   early, few places, captions, a clear voice. Formats move; break a point on purpose if the user wants to, and look at the result.
3. **Style - the user's.** World, faces, wardrobe, captions, tone and graphics. The numbers in this skill describe
   the tested defaults, not the only way. Offer the options in `styles.md`, build one sample in the chosen style, let the user judge it.

## Workflow
**Once per user (setup, after the mandatory input check)** - if the user's tools already exist, read their `TOOLS.md` and go straight to the per-video steps:
1. Check the environment: Roblox Studio with its built-in MCP server connected to the agent (Studio's Assistant settings, "MCP Servers";
   Roblox's guide: create.roblox.com/docs/studio/mcp), a place file saved under a clear name, Python 3.10+, ffmpeg.
   Verify the actual R6 Motor6D joints before considering any place setting change.
2. Build the user's tools in their project folder, small and testable (`references/pipeline.md` describes one proven way and its traps;
   adapt it freely): Studio client, Luau modules, plan resolver,
   stills tool, render loop, assembly, voice, quality report. Run a two-sentence story through the whole chain once, then write `TOOLS.md`.
   Reuse them for every video.
3. Reuse the approved Classic HD style. Only if a different style is requested, agree on that style (`references/styles.md`): first the colour look as a picture choice (one sample corner rendered in three looks),
   then at most 2-3 questions about feeling and taste and links to creators they like. Change the sample until they say yes.
   Unchosen areas stay on the defaults.
4. Build their cast: if they want a recurring hero, 2-3 options in their style, shown as a sheet; the user picks; save it. Draw their face set (`references/characters_and_faces.md`).
5. Build the places their stories need (`references/world_and_light.md`). New stories add places over time.

**Per video:**
| # | Step | Read |
|---|---|---|
| 1 | Story: idea -> script. Rule stories: rule, hero, planted details, escalation, twist; other stories keep their own shape. **User approves.** | `story.md`, `viral_patterns.md` |
| 2 | Verify the source voice, lock a music track, transcribe and lock word times | `pipeline.md` 7 |
| 3 | Places and cast needed by this story (reuse, add what is missing), each place with its own people and the story's props | `world_and_light.md`, `characters_and_faces.md` |
| 4 | Reserve the visible return route before planning **place 1 only**. For each sentence specify what the viewer sees and the idea that makes it worth watching, camera route, beats per character, effects | `directing.md`, `camera_and_shots.md`, `animation_and_effects.md`, `pipeline.md` 6 |
| 5 | Measure composition (people in frame, close-up share, field of view), one stills sheet; fix in one pass | `troubleshooting.md`, `pipeline.md` 9 |
| 6 | Render place 1 + assemble, look at it yourself -> **user approves**. While they watch, build and check place 2 (do not render it yet) | `pipeline.md` 2, 8 |
| 7 | Plan the other places the same way (measure, one sheet each), render all in the background, assemble, quality report, fix, show | `pipeline.md` 9 |

## Token and time budget
In the author's runs (toolkit already built) most of the time went into the model reading and writing, not into the scripts: the first
video took 48 minutes to the approved first place. With the rules below, the next one (74 s, 4 places, 46 shots) took 30 minutes to that
point and 76 minutes in total, 32 of them rendering.
- Keep scene state and reports in files so work can resume across chats.
- **Keep a one-page command sheet** (`TOOLS.md`) next to the user's tools: commands, measured times, existing places and anchors, cast
  options. Read it instead of the source code (reading the whole source once cost about 15 minutes, and it stays in context).
- **Plan place by place.** Write the plan for place 1 only, take stills, render it, get the user's yes, then plan the rest. A whole
  50-shot plan in one message was the biggest single cost, and every fix after the stills rewrote it.
- **Short plans through good defaults:** the scene code's default framing is the player camera; write sizes only for accents.
  Fix plans with small edits, not with scripts that rewrite the file.
- **Measure before you render:** the composition check (people in frame, close-up share, field of view) runs in seconds from the plan and
  finds "too close, only one person" before a 15-minute render does.
- **Stills: one sheet per place** (8-12 frames), fix everything you see on it in one pass, then confirm only the frames you changed.
  Looked-at pictures are the biggest token cost of a video; keep sheets small (about 1400 px wide is enough to judge).
- Read a reference when you reach its step, not all at once. `craft.md` (film craft with sources, long) only for specific questions: search it.
- Never pose and capture frames one tool call at a time: the render loop is a script running in the background (~0.3-0.9 s per frame;
  a 60-75 s video takes ~15-35 minutes). Wait for it to finish; do not poll.
- Read the quality report as text first. Things made once per user (tools, hero, face set, places in the saved place file) are reused, never rebuilt.

## Talking to the user
- Talk in their language. Use the supplied recording’s language for captions unless the user specifies another.
- Ask about feelings and choices they can judge ("should the shock feel bigger?", "which hero?"), never about technique; give one recommendation.
- After criticism: measure and look first, then change one thing, then show the same moment again. Keep every version; never overwrite an approved one.

## References
- `references/styles.md` - the style menu: options per area (world, body, faces, camera, captions, voice, tone, graphics, music) and how to choose
- `references/directing.md` - staging each sentence so it is funny, exciting, mysterious, eerie or warm, without adding story
- `references/viral_patterns.md` - what hits do and weak videos do not (story, hook, places, camera, look, cast, faces, captions, sound)
- `references/story.md` - structure, writing rules, hook check
- `references/camera_and_shots.md` - shot size per sentence, move or cut, routes, distances, 9:16 framing, keeping the camera out of things
- `references/world_and_light.md` - finding and loading kits safely, building places, life, mood light, colour
- `references/characters_and_faces.md` - dressing R6 by code, the cast system, drawing a face set, sharp faces in Studio, dosing
- `references/animation_and_effects.md` - stepping animations, poses, acting timing, flicker-free effects
- `references/pipeline.md` - what to build and how it fits together, with code for the traps (Studio MCP, rendering, camera, faces, light, voice, assembly, QA)
- `references/craft.md` - film craft research with sources (cutting, moves, framing math, acting, light)
- `references/troubleshooting.md` - every known bug and its fix
