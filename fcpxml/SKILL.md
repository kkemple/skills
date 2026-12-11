---
name: fcpxml
description: >-
  Use when generating, assembling, validating, or patching Apple Final Cut Pro
  XML (FCPXML 1.8–1.15) timelines: building a project from media files, an edit
  decision list, transcript cut, or shot log; adding clips, gaps, transitions,
  titles, connected clips, markers, or chapter markers; or checking an exported
  .fcpxml/.fcpxmld. Not for FCP7/Premiere xmeml. Doctrine: URLs live on
  media-rep, not asset; spine offsets are contiguous and transitions take no
  spine time; child times are in the parent clip's source time; every time is a
  frame-aligned rational; validate against the DTD that matches the version you
  write.
---
# Apple Final Cut Pro XML (FCPXML) Skill

Generate FCPXML that Final Cut Pro imports cleanly. Write **1.9 for broad compatibility** (FCP 10.4.9 and later) unless the user needs a newer feature; current FCP 13 reads and writes 1.15.

## When to Use

- Assembling a Final Cut Pro timeline from a list of media files, an edit decision list, a transcript cut, or a shot log.
- Programmatically creating projects, events, markers, chapter markers, titles, and connected clips for FCP.
- Converting another tool's cut list into something FCP can import (File > Import > XML…).
- Inspecting or patching an `.fcpxml` / `.fcpxmld` exported from FCP.

Not for Premiere/Resolve "FCP7 XML" (`xmeml`) — that is a different, older format.

## Workflow

1. **Pick format and version** — resolution, frame rate, FCPXML version (tables below).
2. **Define resources** — one `<format>` per timeline format, one `<asset>` per media file with a `<media-rep>` holding the absolute `file://` URL, `<effect>` for every title/transition you reference.
3. **Build the spine** — sequential `<asset-clip>` / `<gap>` elements whose `offset`s are contiguous, plus `<transition>`s between them.
4. **Add layers** — connected clips, titles, markers as children of a spine clip, with non-zero `lane`.
5. **Snap every time to the frame grid** — offsets, starts, and durations must be whole multiples of `frameDuration`.
6. **Validate** — well-formedness, DTD (if available), paths exist, IDREFs resolve, timing adds up.
7. **Import into FCP** — File > Import > XML… (FCP runs on macOS only; on Linux you can generate and validate but not import).

## FCPXML Version Compatibility

| FCPXML | Introduced in | Notes |
|---|---|---|
| 1.8 | FCP 10.4.x | |
| 1.9 | FCP 10.4.9 (Apple's stated minimum for 1.9) | `<media-rep>` inside `<asset>` — **recommended baseline** |
| 1.10 | FCP 10.6 | New `.fcpxmld` bundle export format |
| 1.11 | FCP 10.6.x | |
| 1.12 | FCP 10.8 | |
| 1.13 | FCP 11.0 | Stereo-3D/spatial video attributes |
| 1.14 | FCP 12.0 | |
| 1.15 | FCP 13.0 (Nov 2026) | Current |

Newer FCP imports older FCPXML; older FCP rejects a newer `version`. The `version` attribute is `#FIXED` in each DTD, so validate against the DTD that matches the version you write.

**DTDs:** Apple ships them inside the app bundle (typically `Final Cut Pro.app/Contents/Frameworks/Interchange.framework/Versions/A/Resources/FCPXMLv1_*.dtd`; `find` for `FCPXMLv1_*.dtd` if that moved) and links the latest from developer.apple.com ("FCPXML Reference" > Document Type Definition). Third-party mirrors exist on GitHub if you are not on a Mac. Treat a mirror as a convenience and say which one you used.

## Basic Project Structure

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>

<fcpxml version="1.9">
    <resources>
        <format id="r1" name="FFVideoFormat1080p24"
                frameDuration="100/2400s" width="1920" height="1080"/>

        <asset id="a1" name="clip1" start="0s" duration="120s"
               hasVideo="1" hasAudio="1" format="r1">
            <media-rep kind="original-media" src="file:///Users/me/Media/clip1.mov"/>
        </asset>
    </resources>

    <library location="file:///Users/me/Movies/MyLibrary.fcpbundle/">
        <event name="Event 2026-11-30">
            <project name="My Project">
                <sequence format="r1" duration="120s" tcStart="0s" tcFormat="NDF">
                    <spine>
                        <!-- Timeline clips go here -->
                    </spine>
                </sequence>
            </project>
        </event>
    </library>
</fcpxml>
```

`<library>` is optional: the root may hold `<event>`s directly (FCP asks which library to import into).

## Resource Definitions

### Format

```xml
<!-- 1080p @ 24fps (FCP writes 100/2400s; 1/24s is the same rational) -->
<format id="r1" name="FFVideoFormat1080p24"
        frameDuration="100/2400s" width="1920" height="1080"/>

<!-- 4K UHD @ 29.97fps -->
<format id="r2" name="FFVideoFormat2160p2997"
        frameDuration="1001/30000s" width="3840" height="2160"/>

<!-- 1080p @ 29.97fps (NTSC) -->
<format id="r3" name="FFVideoFormat1080p2997"
        frameDuration="1001/30000s" width="1920" height="1080"/>
```

The `name` should agree with `frameDuration`/size; if unsure, omit `name` and give `frameDuration`, `width`, `height` (FCP treats it as a custom format).

### Asset

Each media file is an `<asset>` with one or more `<media-rep>` children. **The file URL lives on `<media-rep src>`, not on `<asset>`** — the DTD has no `src` attribute on `asset`, so `<asset src=…>` fails validation.

```xml
<asset id="a1" name="Interview_001"
       start="0s" duration="600s"
       hasVideo="1" hasAudio="1" audioSources="1" audioChannels="2" audioRate="48000"
       format="r1">
    <media-rep kind="original-media"
               src="file:///Volumes/Media/interview.mov"/>
</asset>
```

`asset start`/`duration` describe the source media's own timecode range. Read real values with `ffprobe` (`-show_entries stream=r_frame_rate,duration:format_tags=timecode`) rather than guessing; a clip whose `start + duration` runs past the asset's range imports with missing frames.

## Timeline Construction

### Clip placement in the spine

The spine is a magnetic, sequential storyline: each element's `offset` is where it begins on the parent timeline, and **the next element's offset is the previous element's `offset + duration`**.

```xml
<spine>
    <!-- 0s–30s, source 0s–30s of a1 -->
    <asset-clip name="Opening" ref="a1" offset="0s" start="0s" duration="30s"/>
    <!-- 30s–45s, source 10s–25s of a2 -->
    <asset-clip name="B-Roll" ref="a2" offset="30s" start="10s" duration="15s"/>
    <!-- 45s–65s, source 120s–140s of a1 -->
    <asset-clip name="Conclusion" ref="a1" offset="45s" start="120s" duration="20s"/>
</spine>
```

**Key timing attributes:**
- `offset` — where the element starts in its **parent's** time coordinates
- `start` — in-point within the source media (omit = asset start)
- `duration` — how long it plays

### Gaps (empty space)

```xml
<spine>
    <asset-clip ref="a1" offset="0s" duration="30s"/>
    <gap name="Gap" offset="30s" duration="5s"/>
    <asset-clip ref="a2" offset="35s" duration="30s"/>
</spine>
```

### Transitions

A `<transition>` sits between two spine elements and takes **no spine time of its own**: it overlaps the end of the outgoing clip and the start of the incoming clip, centered on the cut. The incoming clip's offset is still the outgoing clip's end.

```xml
<resources>
    <effect id="fx1" name="Cross Dissolve"
            uid="FxPlug:4731E73A-8DAC-4113-9A30-AE85B1761265"/>
</resources>
...
<spine>
    <asset-clip ref="a1" offset="0s" start="0s" duration="30s"/>
    <!-- cut at 30s; a 2s dissolve covers 29s–31s -->
    <transition name="Cross Dissolve" offset="29s" duration="2s">
        <filter-video ref="fx1" name="Cross Dissolve"/>
    </transition>
    <asset-clip ref="a2" offset="30s" start="5s" duration="30s"/>
</spine>
```

**Handles:** the dissolve needs half its duration of unused media on each side — a1 must have media past 30s and a2 must have `start` ≥ 1s. With no handle, FCP shortens or drops the transition.

### Connected clips / picture-in-picture

Connected clips are children of a spine clip with a non-zero `lane` (positive above, negative below for audio). **Their `offset` is in the parent clip's source time**, so add the parent's `start`.

```xml
<spine>
    <!-- parent plays source 100s–160s -->
    <asset-clip ref="a1" offset="0s" start="100s" duration="60s">
        <!-- appears 10s into the parent: 100s + 10s = 110s -->
        <asset-clip ref="a2" lane="1" offset="110s" start="0s" duration="15s">
            <adjust-transform position="20 15" scale="0.3 0.3"/>
        </asset-clip>
    </asset-clip>
</spine>
```

`adjust-transform position` is not in pixels; it is in FCP's viewer units (percent-of-frame-height style). Check against an FCP export if exact placement matters.

### Titles and text

Titles reference an `<effect>` (a Motion template) and define their text styles inline with `<text-style-def>`. A `<text-style ref>` must point at a `text-style-def id` in the same title.

```xml
<resources>
    <effect id="fx2" name="Basic Title"
            uid=".../Titles.localized/Bumper:Opener.localized/Basic Title.localized/Basic Title.moti"/>
</resources>
...
<gap name="Title Gap" offset="0s" duration="5s">
    <title ref="fx2" lane="1" offset="0s" duration="5s" name="Chapter Title">
        <text>
            <text-style ref="ts1">Welcome to the Video</text-style>
        </text>
        <text-style-def id="ts1">
            <text-style font="Helvetica" fontSize="72" fontColor="1 1 1 1" alignment="center"/>
        </text-style-def>
    </title>
</gap>
```

The safest way to get a title's exact `uid` and parameters is to build one in FCP, export FCPXML, and copy it.

### Markers

Marker `start` is in the parent clip's **source** time (same rule as connected clips).

```xml
<asset-clip ref="a1" offset="0s" start="0s" duration="120s">
    <marker start="15s" duration="100/2400s" value="TODO: Add B-roll here"/>
    <chapter-marker start="30s" duration="100/2400s" value="Chapter 2: Setup"/>
    <marker start="45s" duration="100/2400s" value="Key moment" completed="0"/>
</asset-clip>
```

`completed="0"` makes it a to-do marker; `completed="1"` a completed one.

## Complete Project Template

Validated against the Apple 1.13 DTD with `version` changed to match; the same elements are valid in 1.9.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>

<fcpxml version="1.9">
    <resources>
        <format id="r1" name="FFVideoFormat1080p24"
                frameDuration="100/2400s" width="1920" height="1080"/>
        <effect id="fx1" name="Cross Dissolve"
                uid="FxPlug:4731E73A-8DAC-4113-9A30-AE85B1761265"/>
        <effect id="fx2" name="Basic Title"
                uid=".../Titles.localized/Bumper:Opener.localized/Basic Title.localized/Basic Title.moti"/>
        <asset id="a1" name="clip_001" start="0s" duration="120s"
               hasVideo="1" hasAudio="1" format="r1">
            <media-rep kind="original-media" src="file:///Users/me/Media/clip1.mov"/>
        </asset>
        <asset id="a2" name="clip_002" start="0s" duration="90s"
               hasVideo="1" hasAudio="1" format="r1">
            <media-rep kind="original-media" src="file:///Users/me/Media/clip2.mov"/>
        </asset>
    </resources>

    <library location="file:///Users/me/Movies/MyLibrary.fcpbundle/">
        <event name="Import Event">
            <project name="Assembled Project">
                <!-- 5s title + 60s + 85s = 150s -->
                <sequence format="r1" duration="150s" tcStart="0s" tcFormat="NDF">
                    <spine>
                        <gap name="Title Gap" offset="0s" duration="5s">
                            <title ref="fx2" lane="1" offset="0s" duration="5s" name="Project Title">
                                <text>
                                    <text-style ref="ts1">Project Title</text-style>
                                </text>
                                <text-style-def id="ts1">
                                    <text-style font="Helvetica" fontSize="72" fontColor="1 1 1 1"/>
                                </text-style-def>
                            </title>
                        </gap>
                        <!-- 5s–65s, source 10s–70s of a1 -->
                        <asset-clip name="Opening" ref="a1" offset="5s" start="10s" duration="60s"/>
                        <!-- cut at 65s; dissolve 64s–66s; a1 has media past 70s, a2 starts at 5s -->
                        <transition name="Cross Dissolve" offset="64s" duration="2s">
                            <filter-video ref="fx1" name="Cross Dissolve"/>
                        </transition>
                        <!-- 65s–150s, source 5s–90s of a2 -->
                        <asset-clip name="Middle Section" ref="a2" offset="65s" start="5s" duration="85s"/>
                    </spine>
                </sequence>
            </project>
        </event>
    </library>
</fcpxml>
```

## Timing Calculations

### Frame duration reference

| Frame rate | `frameDuration` |
|---|---|
| 23.976 fps | `1001/24000s` |
| 24 fps | `100/2400s` (= `1/24s`) |
| 25 fps | `100/2500s` (= `1/25s`) |
| 29.97 fps | `1001/30000s` |
| 30 fps | `100/3000s` (= `1/30s`) |
| 50 fps | `100/5000s` |
| 59.94 fps | `1001/60000s` |
| 60 fps | `100/6000s` |

FCP 11+ timelines also support 90, 100, and 120 fps.

### Frame-aligned time strings

**Every time value must land on a frame boundary** of the sequence (or clip) format, or FCP warns "not on an edit frame boundary" and snaps or rejects. At NTSC rates whole seconds are *not* frame-aligned (`30s` at 29.97 fps is 899.1 frames). Compute in frames, then format:

```python
from fractions import Fraction

FRAME = {  # frame duration as a Fraction of a second
    23.976: Fraction(1001, 24000), 24: Fraction(1, 24), 25: Fraction(1, 25),
    29.97: Fraction(1001, 30000), 30: Fraction(1, 30), 50: Fraction(1, 50),
    59.94: Fraction(1001, 60000), 60: Fraction(1, 60),
}

def fcp_time(frames: int, fps) -> str:
    """Frame count -> FCPXML rational time string."""
    t = FRAME[fps] * frames
    return f"{t.numerator}s" if t.denominator == 1 else f"{t.numerator}/{t.denominator}s"

def seconds_to_frames(seconds: float, fps) -> int:
    """Snap a wall-clock time to the nearest frame."""
    return round(Fraction(seconds).limit_denominator(1_000_000) / FRAME[fps])

def parse_fcp_time(s: str) -> Fraction:
    s = s.rstrip("s")
    n, _, d = s.partition("/")
    return Fraction(int(n), int(d or 1))

assert fcp_time(24, 24) == "1s"
assert fcp_time(1, 29.97) == "1001/30000s"
assert seconds_to_frames(30, 29.97) == 899
```

Keep all arithmetic in `Fraction` (never floats) and only format at the end.

## Generating Programmatically

Build with `xml.etree.ElementTree` (or `lxml`) instead of string templates, so escaping (`&`, `<`, quotes in clip names and marker text) is automatic. Turn file paths into URLs with `pathlib.Path(p).resolve().as_uri()` — it percent-encodes spaces and non-ASCII characters, which raw `file://` + path does not.

## Pitfalls

- **`src` on `<asset>`** — not in the DTD; put it on `<media-rep>`. Every asset needs at least one `<media-rep>`.
- **Absolute, percent-encoded `file://` URLs** — relative paths and raw spaces break import. Paths must exist on the Mac that imports the file (generate with the user's real paths on that Mac, not paths from the machine where you generate the file).
- **Spine offsets must be contiguous** — next `offset` = previous `offset + duration`. Overlapping or gapped offsets get re-laid out or rejected; use `<gap>` for intentional space.
- **Transitions take no spine time** — center the transition `offset` on the cut (`cut - duration/2`); don't pull the next clip earlier. Leave media handles.
- **Child times are in the parent's source time** — connected clips, titles inside clips, and markers use the parent's `start` as their origin, not the timeline.
- **Frame alignment** — NTSC rates need rational `1001/…` values computed from frame counts; never `0.0333s` or whole seconds by assumption.
- **IDs are XML IDs** — unique across the whole document (formats, assets, effects, `text-style-def`, …) and must start with a letter. Every `ref`/`format` IDREF must resolve.
- **`text-style ref` needs a matching `text-style-def`** inside the same title.
- **Anchored items need non-zero `lane`** — a title or connected clip inside a clip/gap without `lane` is invalid.
- **Version vs features** — 1.11+ elements in a file marked 1.9 fail; an older version in newer FCP is fine. `.fcpxmld` (1.10+) is a bundle directory containing `Info.fcpxml`.
- **Sequence `duration`** should equal the end of the last spine element.

## Verification

1. **Well-formed:** `xmllint --noout project.fcpxml` or `python -c "import lxml.etree as e; e.parse('project.fcpxml')"`.
2. **DTD-valid:** with the matching DTD, `xmllint --noout --dtdvalid FCPXMLv1_9.dtd project.fcpxml`, or in Python `lxml.etree.DTD(open(dtd)).validate(tree)` and print `error_log`.
3. **IDREFs resolve and IDs are unique** (the DTD check covers this).
4. **Timing:** walk the spine with `parse_fcp_time` and assert contiguity, `offset % frameDuration == 0` for every time, sequence `duration` equals the last element's end, and each clip's `start + duration` fits in its asset.
5. **Paths:** every `media-rep src` points to a file on the importing machine (check there, or confirm with the user).
6. **Import** in FCP when a Mac is available; read any import warnings log FCP shows.
