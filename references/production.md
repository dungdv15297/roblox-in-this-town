# Production checks for Roblox story videos

Apply to every agent creating story footage, including samples, rerenders and delegated scenes. Follow SKILL.md and the story/approval workflow too. Use the latest approved Four Steps Left HD look as a visual reference, never reuse its characters, dialogue, paths or timings by accident. Existing TOOLS.md, older previews and optional examples do not relax these checks.

## How to run

Set S to the directory containing this SKILL.md. Set ROOT to the active folder containing source audio, OUT to a fresh writable production directory. Run the Python checks with ffprobe and ffmpeg on PATH. Save stdout as JSON per stage. A missing tool, error, absent evidence or FAIL means the stage is incomplete. Fix the cause and rerun. Never edit measurements to pass. If a genuine blocker remains, tell the user what failed. Do not deliver a substitute or label an unchecked render complete. Only an explicit user change can replace a requested constraint. Record the change and verify the replacement criterion separately.

## 1. Identify and lock the audio sources first

Find the original narration in the current story folder or workspace, including an `audio/` subfolder. Prefer `voiceover.mp3` and inspect equivalents such as `narration.wav`. Use `--voice` for an explicitly supplied recording or a different path. Exclude renders, earlier stories, generated speech, previews and intermediate mixes.

For each new production, randomly select exactly one decodable track from `assets/bg_music`. Use the active story folder's library when it contains usable tracks, then the installed skill's library. Keep only tracks available for use in the video. Pass `--music` when the user specifies a track. If both libraries are empty or unusable, request a usable track or library file. Continue independent work. Never generate a replacement score or omit music to bypass the input check.

    python3 "$S/scripts/check.py" inputs "$ROOT" --inputs-report "$OUT/inputs.json"

The inputs command saves the resolved music and voice paths, codecs, durations and hashes. Keep this report with the production and pass it to all later checks. Re-running inputs with the same report reuses the same track. Carry that report into previews and revisions of the same story. To honor an explicit music change, create a fresh inputs report and rebuild the mix. Read the selected path from `inputs.music.file` for the actual assembly. Do not redirect stdout to the same file passed to `--inputs-report`.

Check real codecs and durations. A WAV may be named .mp3. Transcribe locally with word times, compare with this story, remove spurious ASR repeats and review mismatches. A clearly supplied updated take sets the spoken text and clock. Resolve unrelated or uncertain recordings before building to them. Use the same time map for acting, graphics, effects and captions. Apply these defaults once to the original tracks unless the user overrides them.

- Voice at 1.1× playback speed with pitch rising by the same factor. Probe the input sample rate R, set the playback rate to round(R × 1.1), then resample to 48 kHz. For a 44.1 kHz source use `asetrate=48510,aresample=48000`. Keep the original transcript and divide source word times and duration by 1.1 for the edit. Drive source-time poses with output seconds × 1.1. Check actual output length and the last word. For an explicit duration target, adjust pauses first and reconcile any conflict with the requested speed. Never cut through speech.
- Background music at 1.2× tempo with original pitch preserved using `atempo=1.2`. Record both rates and pitch treatments in the mix report. Keep music under the voice, trim or loop cleanly, duck under speech and match the music across the replay boundary with a beat-aligned cut or short crossfade. Keep effects subordinate.

### Sound effects

Audition the existing files under the story or skill's `assets/sfx`. Choose by visible action, such as a short pop for an appearance, a whoosh for a fast move, or a thud for a landing. Place the effect at the frame of the event using finished playback time. Leave the beat clean when no sound fits. Keep cue transients clear of the stressed word and apply short fades where a trim would click. Check the end-to-start replay for a clipped or duplicated effect.

For each effect save its path, playback time, gain and story cue with the mix. Pass an optional `--sfx-plan "$OUT/sfx-cues.json"` to `check.py final` to verify logged assets and cue times. The JSON file is an array of objects with `file` (absolute path), `time` (playback seconds), `gain_db` and `cue` (a description of the action). Check the actual mix too.

## 2. Studio and cast

Use a real Roblox Studio Play client and the intended place. Follow the current Studio tool instructions. Save the initial device, orientation, scaling, resolution, pixel density, camera, overlay and lighting state. Work in a temporary set. Restore state on success and failure. Never publish, alter saved game settings or upload without user authorization.

For every human, including extras, use a real engine R6 rig. Create via Players:CreateHumanoidModelFromDescriptionAsync(desc, Enum.HumanoidRigType.R6) or reuse a verified R6. Validate Humanoid.RigType and all six active Motor6D connections. Author original clothes, faces and props. Parts may dress the rig. Do not replace it with a Part puppet, R15, a 2D drawing or an offline reconstruction.

## 3. Plan and measure BEFORE capture

### V2 staging and pacing
Use The NPC Infection V2 as the visual reference for new stories, previews and revisions. Adapt the following pattern to each script. Apply timings in finished playback seconds after voice retiming.

- Open from high above with a clear focal point. V2 starts 46 studs up and sweeps down to roughly 8 studs in about one second. Use color, position and a landmark to keep the subject easy to track. Make the face and action readable within 1–1.5 seconds. During the opening line show the trigger, escalation and visible consequence. In V2 a bystander waves three times and an interaction button appears. Introduce the leads after the demonstration. Invent an equivalent action for the current story.
- Carry the same pace through dialogue, repeated actions and the payoff. Plan a meaningful visual change about every 1–2 seconds as a starting rhythm. On a repeated line reveal different information each time, for example a two-shot, the listener's reaction, then a revealing detail. Alternate moving wide views, tracking or side angles, brief low or high views, prop inserts and reactions. Return to a wider view to restore geography. Hold longer for readable text, suspense or a clear emotional beat.
- For each beat record the spoken cue, action, camera move or cut and what the viewer discovers. Small pans, zoom pulses and changing captions alone do not resolve a static sequence. Review the opening, middle and final third separately. Flag stretches over three seconds with essentially the same staging and revise them unless the hold serves a specific purpose. Use the shot plan and playback to distinguish movement from cuts.

Read camera_and_shots.md sections 1b, 2 and 3. After the opening dive, default to vertical FOV 69 degrees, 12–15 studs from the main action and 8–10 studs above the local floor. Aim down 15–30 degrees. Move with the cast. Establish each location within two seconds and keep whole bodies and hazards in frame. Widen further for multi-character action. Reserve short inserts and reactions for story beats. No successive close-ups. Avoid a sequence of isolated talking heads.

Copy scripts/measure.luau into the production folder. Bind the cast container, pure pose(t), time interval in source seconds and actual floor Y per shot. Set last explicitly and replace the example bindings. Use the correct world ground level for elevated sets. Pose must set CurrentCamera.Focus to the main subject or action point synchronously with CFrame, using vertical FOV. Include every human rig in the container. Run the script via execute_luau on Client, save its returned JSON object as scene.json. Check the cast list against the storyboard. Check each preview and the whole finished plan separately. Re-measure after changing camera, cast, framing or timing.

    python3 "$S/scripts/check.py" plan "$ROOT" --inputs-report "$OUT/inputs.json" --scene "$OUT/scene.json" > "$OUT/plan.json"

A majority of samples must meet each base range separately (55–70° FOV, 7–13 studs high, 9–16 studs to action, 15–30° down). At least 75% must be 9 studs or farther. These guardrails allow brief details and wider shots. No more than 15% may have head height at least 18% of the image. Aim for 45–55% wide/full, 30–40% medium, 10–15% tight, 5–10% inserts, 40–60% showing multiple people where the story supports it. Inspect every shot plus a first-three-second strip at 0.25 s intervals and full-size faces. The script estimates head size from rig geometry and counts projected centers. It cannot detect occlusion, clipping by props, zoom added in post or the wrong focus. Review actual cropped pictures, resolve these issues and explain intentional composition exceptions.

## 4. Native capture and raw-file proof

Use the Studio device simulator in Client, portrait orientation. Use an active portrait-capable device (tested on iphone_16_pro_max). The API expects the longer dimension first even in portrait. Test this configuration:

    local svc = game:GetService("StudioDeviceSimulatorService")
    svc:SetOrientationAsync(Enum.ScreenOrientation.Portrait)
    svc:SetResolutionAsync(1920,1088)
    svc:SetScalingModeAsync(Enum.DeviceSimulatorScalingMode.ActualResolution)

Wait for the device and scene to settle. Record a 2–5 second motion test via Studio video_capture in Client. Check the original MP4 returned by Studio. ViewportSize, screenshot dimensions and the export size alone cannot prove native recording. A nominal 1080 setting has produced 1072 pixels. Reconfigure and retest if either dimension is short. The verified 1088×1920 source needs only crop=1080:1920:4:0. Never upscale, pad, stretch, or enlarge a small render with enhancement tools. Keep proof frames and original raw takes.

    python3 "$S/scripts/check.py" preflight "$ROOT" --inputs-report "$OUT/inputs.json" --scene "$OUT/scene.json" --raw "$OUT/probe.mp4" > "$OUT/preflight.json"

Require PASS before production recording. Keep Studio visible. Record about 20–22 s of action per take to leave room for start/stop overhead under the observed 30 s cap. Use absolute voice time, a removable slate and deterministic poses. Check each original take with the same preflight command, inspect capture warnings, verify actual usable coverage excluding slates and re-record missing spans. Do not infer coverage from a successful stop. Align to audio, remove slates, crop centrally and encode 1080×1920 at 30 fps with captions and stereo audio. Lower-resolution sheets are internal inspection aids only.

## Loop continuity
Design both ends before building the first location. Plant a shared landmark or sightline in the last scene and let viewers follow it back to the original subject. V2 shows the opening plaza through the kitchen window, rises past the characters, flies through the open window and climbs above the same orange-shirted bystander. Choose a route native to the next story. A generic tilt into the sky followed by a reset to an unrelated shot fails this check.
Inspect the entire path at intermediate frames, especially around heads, walls, window frames and floor edges. Verify the opening subject is recognizable during the return. Rebuild obstructed paths and remeasure after changes.

Build one shared opening camera pose with CFrame, Focus and vertical FOV. Save the subject positions, lighting, props and audio cue. Begin above the action looking down, then lower the camera smoothly toward the subject. In the closing shot start below the subject looking up, then lift the camera and tilt back down to the exact saved opening pose. Keep the low angle brief and include it in the normal whole-plan checks.

Treat the first frame of the next play as the endpoint of the rise. Ease the vertical motion through the high point and into the descent. Sample the end exclusively so the apex appears once. Match the cast, props and lighting at the seam. Compare the last and first frames and nearby motion on replay and fix any camera snap, freeze or jump in framing. Preserve the reveal. Avoid duplicated frames, black frames, end cards and silence at the join. Keep the supplied speech intact. If a locked recording prevents a spoken loop, flag it and request a revised take before capture.

## 5. Verify each deliverable

For every complete short, play the exported last two seconds directly into the first two seconds twice with sound. Check sentence flow, motion, music, effects and caption timing across the join. Fix jumps, clipped words, clicks or stray captions and recheck. Save the line pair, visual transition and playback result with the QA report. A partial preview only needs its intended return documented.

    python3 "$S/scripts/check.py" final "$ROOT" --inputs-report "$OUT/inputs.json" --scene "$OUT/scene.json" --raw "$OUT"/HD[0-9]*.mp4 --output "$OUT/master.mp4" --seconds 60 > "$OUT/final.json"

Pass all raw takes used, excluding probes and old takes. Use the requested duration for this output, not a preset 60 seconds. Compare audio hashes to inputs.json. Inspect actual mix code or command and listen to the opening, busiest moment and ending to verify BOTH selected recordings are audible, speech clear, final word complete and captions synced. File probes alone cannot verify a mix or prove provenance. Check loudness, peaks, black frames, pauses, timing, cuts, framing and faces per pipeline.md section 9. Save the contact sheet, hook strip, audio mix record and reports alongside the project. Report actual capture dimensions, output settings, rig and framing checks, source filenames, material edits and any remaining limitations. Do not claim PASS from a partial check.
