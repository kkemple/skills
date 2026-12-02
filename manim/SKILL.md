---
name: manim
description: >-
  Use when writing, debugging, or rendering Manim Community Edition math
  animations in Python (checked on v0.22.1): scenes and their lifecycle,
  mobjects, Text/MarkupText, Tex/MathTex and Typst, axes and function graphs,
  updaters and ValueTrackers, transforms and the animation catalog, moving,
  zoomed and 3D cameras, manim.cfg and the 0.22 CLI (--format, cache clear,
  sections), render output, and LaTeX or transform failures. Pair with
  manim-examples for gallery code. Doctrine: build before you animate; pick the
  transform by meaning; remove updaters when done; iterate at -ql and check the
  last frame before rendering high.
---
# Manim: Complete SDK Reference & Best Practices Guide

> **Checked against Manim Community v0.22.1** (Python 3.13, Cairo renderer, TeX Live + `dvisvgm`). Every Python block in this file renders at `-ql` on that version and every CLI line uses a flag that exists in `manim render --help`. v0.22.0 reworked output selection, so commands copied from pre-0.22 tutorials often fail. See *What changed in 0.21–0.22* below.

## Executive Summary

**Manim Community Edition** (ManimCE) is a Python library for precise, programmatic mathematical animation. Grant Sanderson (3Blue1Brown) wrote the original; the community edition is a separate, maintained fork with a different API from his `manimgl`. Code written for one rarely runs on the other: `from manim import *` is ManimCE, `from manimlib import *` is manimgl.

### Core Architecture

- **Renderers**: Cairo (default, CPU, most complete) or OpenGL (`--renderer opengl`, GPU, live preview window with `-l`; some mobjects and features differ).
- **Output formats** (`--format`): `auto` (default: MP4, or MOV when transparent), `mp4`, `mov`, `webm`, `gif`, `png` (last frame only), `png-sequence` (every frame), `none` (run the scene, write nothing).
- **Coordinates**: right-handed (x right, y up, z out of the screen), origin at frame center. The default frame is 14.22 × 8 scene units (`config.frame_width`, `config.frame_height`), whatever the pixel resolution.
- **Default render**: 1920×1080 at 60 FPS (quality `h`).
- **Quality presets** (`-q`): `l` 854×480@15, `m` 1280×720@30, `h` 1920×1080@60, `p` 2560×1440@60, `k` 3840×2160@60.

### Design Patterns

- **Scene lifecycle**: subclass `Scene`; Manim calls `setup()`, then `construct()`, then `tear_down()`.
- **Mobject hierarchy**: `Mobject` → `VMobject` (cubic Bézier paths) → shapes, text, axes. `Group` holds any mobjects; `VGroup` holds only `VMobject`s.
- **Animation composition**: `AnimationGroup`, `Succession`, `LaggedStart`, `LaggedStartMap`.
- **Updaters**: per-frame callbacks `mob.add_updater(lambda m: ...)` or `lambda m, dt: ...` (time-based).
- **Cascading configuration**: library `manim.cfg` → user `manim.cfg` → folder `manim.cfg` (or `-c FILE`) → CLI flags → `config.x = ...` / `tempconfig` in code.

### Core Doctrine

- **Build before you animate**: create, style, and position every mobject first, then write the `play()` timeline.
- **`Rotate` vs `.animate.rotate`**: `.animate` interpolates start and end *points* linearly, so a half-turn with `.animate.rotate(PI)` collapses through the center. Use `Rotate(mob, angle)` whenever the path of the motion matters; use `.animate` for shifts, scales, and color changes.
- **Pick the transform by meaning**: `Transform` already aligns point counts itself. When the morph scrambles, the fix is a different animation, not manual alignment: `TransformMatchingTex` for equations, `TransformMatchingShapes` for glyph-level reshuffles, `FadeTransform` for unrelated objects.
- **Updater lifecycle**: remove an updater (`remove_updater(f)` with the same function object, or `clear_updaters()`) once it has done its job; updaters keep running on mobjects that are still in the scene.
- **Batch layout**: put related mobjects in a `VGroup` and use `arrange` / `arrange_in_grid` / `next_to` instead of hand-computed coordinates.
- **Iterate cheap**: `-ql` for motion, `-s` for composition, high quality only for the final render.

---

## When to Use Manim

✅ **Ideal Use Cases:**

- Animated explanations of mathematical concepts (calculus, linear algebra, number theory)
- Geometric transformations (morphing, rotations, translations, scaling)
- Annotated equations and diagrams for educational video
- Step-by-step algorithm visualizations
- Function graphs, vector fields, coordinate-system transformations
- Visualizations built from parametric equations
- Geometric logo reveals and intros
- Lecture supplements and course material

### Complementary Tools

- **Static figures**: the `matplotlib` skill for publication plots without animation.
- **Timeline editing**: render each scene (or each section with `--save_sections`) and cut them together in an editor; `--format png-sequence` gives individual frames.
- **Interactive or real-time apps**: a game engine or a web canvas library; Manim renders offline.
- **Copy-ready gallery scenes**: the `manim-examples` skill.

---

## Complete Installation & Workflow

### Quick Start (Recommended Path)

```bash
# Step 1: Install Manim (Python 3.11+)
pip install manim            # or: uv pip install manim

# Optional: LaTeX for Tex/MathTex (needs latex + dvisvgm on PATH)
# macOS:  brew install --cask mactex-no-gui
# Debian/Ubuntu: sudo apt install texlive-latex-base texlive-latex-recommended \
#                  texlive-latex-extra texlive-fonts-recommended texlive-science dvisvgm
# Windows: MiKTeX (miktex.org) or TinyTeX
# Optional: Typst for Typst/MathTypst without a TeX install
#   pip install "manim[typst]"

# Step 2: Verify installation (checks manim, latex, dvisvgm)
manim checkhealth

# Step 3: Create first scene file
cat > scene.py << 'PYEOF'
from manim import *

class FirstScene(Scene):
    def construct(self):
        circle = Circle()
        circle.set_fill(PINK, opacity=0.5)
        self.play(Create(circle))
        self.wait(1)

        square = Square()
        self.play(Transform(circle, square))
        self.wait(1)
PYEOF

# Step 4: Render (-p opens the result when a viewer is available)
manim -pql scene.py FirstScene
# Output: media/videos/scene/480p15/FirstScene.mp4
```

**Linux build note**: pip installs prebuilt wheels for `manimpango` on common platforms. If pip falls back to building it from source, install `pkg-config`, `libcairo2-dev`, `libpango1.0-dev`, a C compiler, and the Python headers (`python3-dev`, or use a uv-managed Python, which ships its headers). An error mentioning `Python.h` means the headers are missing. FFmpeg is not required as a system binary; Manim encodes through PyAV.

### Advanced Installation Options

#### Using uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh      # install uv if missing
uv venv manim-env --managed-python                    # uv-managed Python includes headers
source manim-env/bin/activate                         # Windows: manim-env\Scripts\activate
uv pip install manim                                  # LaTeX is a system install, not a pip package
manim -ql scene.py FirstScene

# Or as a project dependency, without activating:
uv add manim && uv run manim -ql scene.py FirstScene
```

#### Docker

```bash
docker pull manimcommunity/manim
docker run --rm -it -v "$(pwd):/manim" manimcommunity/manim manim -qm scene.py FirstScene
# Output lands in ./media on the host. The image ships a minimal TeX Live (no ctex).
```

#### Jupyter

```python
# Cell 1
from manim import *

# Cell 2: the magic renders the named scene and embeds the video
%%manim -qm -v WARNING NotebookScene
class NotebookScene(Scene):
    def construct(self):
        self.play(Create(Circle()))
```

`%%manim` takes the same flags as `manim render`. Set `config.media_embed = True` to embed the file in the notebook instead of linking it.

#### Development Setup (Contributors)

```bash
git clone https://github.com/ManimCommunity/manim.git
cd manim
uv sync                 # installs dev dependencies into .venv (--all-extras for optional groups)
uv run pre-commit install
uv run pytest
uv run ruff check . && uv run ruff format --check .   # the project uses ruff, not flake8/black
```

### Project Structure

```
my-project/
├── manim.cfg              # Folder-wide configuration (optional)
├── scene.py               # Scene code (module name "scene")
├── assets/                # Images, sounds, SVGs (see assets_dir)
└── media/                 # Generated output (default media_dir)
    ├── videos/scene/480p15/FirstScene.mp4      # {media_dir}/videos/{module}/{quality}/
    ├── videos/scene/480p15/partial_movie_files/ # per-animation cache segments
    ├── images/scene/FirstScene_ManimCE_v0.22.1.png   # -s / --format png
    ├── Tex/               # LaTeX .tex and .svg cache
    └── texts/             # Pango text SVG cache
```

The quality folder name is `{height}p{fps}`, so `-r 1080,1920 -ql` writes to `1920p15/`.

### Render Command Reference (Complete)

#### Basic Syntax

```bash
manim render [OPTIONS] FILE [SCENE_NAMES]...
manim [OPTIONS] FILE [SCENE_NAMES]...     # "render" is the default subcommand
```

Long option names use **underscores** (`--dry_run`, `--disable_caching`, `--output_file`, `--save_sections`). The hyphenated spellings (`--dry-run`) are rejected, except for the 0.21+ encoder options (`--video-codec`, `--pixel-format`, `--encoder-option`, `--max-inflight-encoders`, `--encoder-queue-size`) and `--live-preview`. Single-letter flags combine: `-pql` = `-p -q l`, `-sqh` = `-s -q h`.

#### Most Common Flags (The "Essential Five")

```bash
manim -pql scene.py MyScene          # Preview, low quality (480p@15fps)
manim -pqh scene.py MyScene          # High quality (1080p@60fps)
manim -pqk scene.py MyScene          # 4K (2160p@60fps)
manim -sqh scene.py MyScene          # Save LAST FRAME only as PNG
manim -o myvideo scene.py MyScene    # Custom output filename (one scene only)
```

#### Comprehensive Flag Reference

**Quality & Resolution:**

| Flag | Long Form | Values | Default | Description |
|------|-----------|--------|---------|-------------|
| `-q` | `--quality` | `l`, `m`, `h`, `p`, `k` | `h` | Quality preset |
| `-r` | `--resolution` | `"W,H"` | `1920,1080` | Custom pixel size |
| `--fps` | `--frame_rate` | float | `60` | Override frame rate |

**Output Control:**

| Flag | Long Form | Default | Description |
|------|-----------|---------|-------------|
| `-o` | `--output_file` | — | Output name; rejected with `-a` or several scenes |
| `-a` | `--write_all` | off | Render every scene in the file |
| `-n` | `--from_animation_number` | — | `n0,n1` (inclusive) or `n0` (to the end) |
| `-s` | `--save_last_frame` | off | Last frame as PNG (same as `--format png`) |
| | `--format` | `auto` | `auto`, `mp4`, `mov`, `webm`, `gif`, `png`, `png-sequence`, `none` |
| `-t` | `--transparent` | off | Alpha channel; needs `auto`, `mov`, or `webm` |
| `-0` | `--zero_pad` | `4` | Digits in PNG sequence names |
| | `--media_dir` | `./media` | Root of all output and caches |
| | `--save_sections` | off | Also write one video per `next_section()` |

**Preview & Display:**

| Flag | Long Form | Description |
|------|-----------|-------------|
| `-p` | `--preview` | Open the finished file (either renderer) |
| `-l` | `--live-preview` | Live window (OpenGL); writes no file with `--format auto` |
| | `--show_in_file_browser` | Reveal the output file (replaces old `-f`) |
| | `--preview_command` | Viewer to use, e.g. `vlc` |
| | `--enable_gui`, `--fullscreen`, `--gui_location` | OpenGL interactive GUI |

**Performance & Caching:**

| Flag / Command | Description |
|----------------|-------------|
| `--disable_caching` | Do not reuse cached animation segments |
| `manim cache clear FILE SCENE` | Delete cached segments (replaces `--flush_cache`) |
| `--dry_run` | Run every animation, write no media |
| `--renderer cairo\|opengl` | Choose renderer |
| `--max-inflight-encoders N` | Encode partial movies in parallel with rendering (4 is a good value) |
| `--video-codec`, `--pixel-format`, `--encoder-option KEY=VALUE` | Encoder control, e.g. `--video-codec libx264 --encoder-option crf=18` |

**LaTeX, Logging & Misc:**

| Flag | Long Form | Description |
|------|-----------|-------------|
| | `--tex_template FILE` | Custom LaTeX template |
| | `--no_latex_cleanup` | Keep `.aux`, `.dvi`, `.log` files |
| `-v` | `--verbosity` | `debug`, `info`, `warning`, `error`, `critical` |
| | `--log_to_file` | Write logs to `{media_dir}/logs` |
| | `--silent` | Skip the outdated-version check |
| `-c` | `--config_file FILE` | Use this config file (`-c` is NOT a color flag) |
| | `--seed N` | Fix the random seed |

Assets are not a CLI flag: set `assets_dir` in `manim.cfg` or `config.assets_dir` in code.

#### What changed in 0.21–0.22

| Removed (pre-0.22) | Use instead |
|--------------------|-------------|
| `-i`, `--save_as_gif` | `--format gif` |
| `-g`, `--save_pngs` | `--format png-sequence` (frames go to `media/images/<module>/<Scene>/0000.png`) |
| `--write_to_movie` / `write_to_movie = False` | default `--format auto` / `format = none` |
| `--force_window` | `-l` / `--live-preview` |
| `-f` | `--show_in_file_browser` |
| `--flush_cache`, `flush_cache = True` | `manim cache clear scene.py MyScene` |
| `--custom_folders`, `[custom_folders]` | set `media_dir`, `video_dir`, `images_dir`, ... under `[CLI]` |
| `movie_file_extension` | `format` |
| `[ffmpeg] loglevel`, `config.ffmpeg_loglevel` | `[media] loglevel`, `config.media_loglevel` |
| `TypstMath` (0.21 pre-release name) | `MathTypst` |

Behavior changes in 0.22: an explicit video format (`--format mp4`) fails for a scene with no `play` or `wait` (with `auto` it saves a PNG instead); `-o` is rejected when rendering several scenes; `-o movie.mov --format mp4` writes `movie.mov.mp4`; section videos include the section name; OpenGL renders write files by default.

#### Advanced Usage Examples

**Partial Rendering (Debug Specific Animations):**

```bash
# Animations are counted from 0 (each play() or wait() is one); both ends are included
manim -ql -n 0,10 scene.py MyScene     # animations 0 through 10
manim -ql -n 15 scene.py MyScene       # animation 15 to the end ("-n 15," is rejected)
```

**Transparent Background (Alpha Channel):**

```bash
manim -t scene.py MyScene                   # auto picks MOV (QuickTime Animation, large files)
manim -t --format webm scene.py MyScene     # VP9 with alpha, much smaller
# manim -t --format mp4 ...                 # error: MP4/H.264 has no alpha
```

**Custom Resolution (Non-16:9):**

```bash
manim -r 1080,1080 -o square scene.py MyScene      # 1:1
manim -r 1080,1920 -o vertical scene.py MyScene    # 9:16 vertical video
manim -r 2560,1080 -o ultrawide scene.py MyScene   # 21:9
```

With a non-16:9 resolution Manim keeps `frame_width = 14.22` and grows or shrinks the frame height to match, so a 9:16 render is about 25 units tall and a layout built for the 8-unit default sits in a band across the middle. Set the frame yourself for vertical video, at module level or in `manim.cfg`:

```python
from manim import *

config.frame_width = 9      # scene units; pick a 9:16 pair
config.frame_height = 16

class Vertical(Scene):
    def construct(self):
        self.add(NumberPlane(x_range=[-5, 5], y_range=[-8, 8]), Circle(radius=2, color=RED))
```

**Batch Rendering (Multiple Scenes):**

```bash
manim -a -qh scene.py                        # every scene in the file
manim -qh scene.py IntroChapter1 OutroChapter5
manim -a --format gif -qm scene.py           # all scenes as GIFs (fails on a scene with no play/wait)
```

**Frame-by-Frame Export (Image Sequences):**

```bash
manim -ql --format png-sequence scene.py MyScene
# Output: media/images/scene/MyScene/0000.png, 0001.png, ...
```

**Dry Run (Validate Without Writing Media):**

```bash
manim --dry_run scene.py MyScene      # or --format none
# Executes construct() and every animation, so Python errors surface without encoding
```

**Parallel renders**: give each concurrent `manim` process its own `--media_dir`. Processes sharing one media directory share the `Tex/` cache and can fail with a spurious "Your installation does not support converting .dvi files to SVG" when two compile the same formula at once.

### Configuration File (manim.cfg)

Create `manim.cfg` next to your scene files. Put comments on their own lines; text after a value on the same line becomes part of the value.

```ini
[CLI]
# Output locations ({media_dir}, {module_name}, {quality}, {scene_name} expand)
media_dir = ./outputs
video_dir = {media_dir}/videos/{module_name}/{quality}
images_dir = {media_dir}/images/{module_name}
assets_dir = ./assets

# What to write: auto, mp4, mov, webm, gif, png, png-sequence, none
format = auto

# Quality: a preset (l, m, h, p, k, or low_quality ... fourk_quality)
# or explicit frame_rate / pixel_width / pixel_height
quality = h

# Look
background_color = #1a1a2e
background_opacity = 1

# Behavior
write_all = False
disable_caching = False
max_files_cached = 100
max_inflight_encoders = 4
preview = False
progress_bar = display
verbosity = INFO
log_to_file = False

[video_encoder]
codec = libx264
pixel_format = yuv420p

[video_encoder.options]
crf = 18
preset = slow

[media]
loglevel = ERROR
```

Usage: run `manim scene.py MyScene` with no flags and these settings apply. Tested: this file produces `outputs/videos/scene/1080p60/MyScene.mp4` encoded as H.264 yuv420p.

### Cascading Configuration Precedence

Lowest to highest priority:

```
1. Library-wide config (site-packages/manim/_config/default.cfg)
2. User-wide config (~/.config/manim/manim.cfg on Linux/macOS, %APPDATA%\Manim\manim.cfg on Windows)
3. Folder-wide manim.cfg next to the scene file, or the file passed with -c/--config_file
4. CLI flags (manim -qm ...)
5. Changes made in code (config.background_color = RED, or a tempconfig block)
```

**Precedence Example:**

```ini
# User-wide (~/.config/manim/manim.cfg)
[CLI]
background_color = WHITE
frame_rate = 30
```

```ini
# Folder-wide (./project/manim.cfg)
[CLI]
background_color = BLACK
```

Result for `manim -ql scene.py Demo`: background BLACK (folder beats user), frame rate 15 (the `-ql` preset beats both files).

```python
from manim import *

config.background_color = "#202030"   # module-level: runs when manim imports the file, after CLI parsing

class ConfigDemo(Scene):
    def construct(self):
        self.camera.background_color = "#202030"   # per-scene alternative
        self.play(Create(Circle()))
```

**Rendering from Python** (scripts, notebooks, tests). `tempconfig` restores the previous settings on exit, and output settings are captured when the Scene is constructed, so build the Scene inside the block:

```python
from manim import *

class Programmatic(Scene):
    def construct(self):
        self.play(Create(Square()))

if __name__ == "__main__":
    with tempconfig({"quality": "low_quality", "format": "png", "media_dir": "media"}):
        scene = Programmatic()
        scene.render()
        print(scene.renderer.file_writer.final_file_path)   # where the file went
```

**Key takeaway**: anything set in code wins, and module-level `config.x = ...` runs after the CLI flags are parsed. Read the result from `scene.renderer.file_writer.final_file_path`; 0.22 no longer writes it back to `config.output_file`.

---

## Complete Scene Architecture

### Scene Class Signature & Lifecycle

```python
from manim import *

class Lifecycle(Scene):
    # Scene.__init__(renderer=None, camera_class=Camera, always_update_mobjects=False,
    #                random_seed=None, skip_animations=False)

    def setup(self):
        """Runs before construct(). Shared state for subclasses goes here."""
        self.theme = {"primary": BLUE, "accent": YELLOW}

    def construct(self):
        """OVERRIDE THIS: the animation timeline."""
        self.play(Create(Circle(color=self.theme["primary"])))

    def tear_down(self):
        """Runs after construct() finishes."""
        pass
```

Prefer `setup()` over overriding `__init__`; if you do override `__init__`, accept `**kwargs` and call `super().__init__(**kwargs)` first.

**Renderers:**

| Renderer | Use Case | Pros | Cons |
|----------|----------|------|------|
| Cairo (default) | Most scenes, production renders | Most complete mobject support, deterministic output | CPU-bound; slow on heavy 3D |
| OpenGL | Interactive work, heavy 3D | GPU, live window (`-l`), `self.interactive_embed()` | Some mobjects behave differently; the live window needs a display (file renders worked headless in testing) |

```bash
manim --renderer opengl -ql scene.py MyScene        # writes a file, like Cairo
manim --renderer opengl -l scene.py MyScene         # live window, no file
```

### Scene Object Lifecycle Pattern

```python
from manim import *

class CompleteWorkflow(Scene):
    def construct(self):
        # PHASE 1: BUILD - create all mobjects
        circle = Circle()
        square = Square()
        triangle = Triangle()
        text = Text("Hello World")
        equation = MathTex(r"\int_0^\infty e^{-x}\,dx = 1")

        # PHASE 2: CONFIGURE - style and position before any animation
        circle.set_fill(PINK, opacity=0.5).set_stroke(WHITE, width=4).shift(LEFT * 2)
        square.set_color(BLUE).scale(1.5).next_to(circle, RIGHT, buff=0.5)
        triangle.set_fill(GREEN, opacity=0.8).to_edge(DOWN)
        text.to_edge(UP)
        equation.next_to(text, DOWN)

        shapes = VGroup(circle, square, triangle)
        annotations = VGroup(text, equation)

        # PHASE 3: ANIMATE - the timeline
        self.play(Create(circle), Write(text), run_time=2, rate_func=smooth)   # parallel
        self.play(Create(square))                                              # sequential
        self.play(Transform(circle, square.copy()))
        self.wait(0.5)

        self.play(
            square.animate.shift(RIGHT * 2),
            circle.animate.scale(0.5),
            Rotate(triangle, PI / 4),
            run_time=1.5,
        )

        # Succession plays its parts one after another (default lag_ratio=1)
        self.play(Succession(FadeOut(shapes), FadeIn(annotations[1].copy().shift(DOWN * 2))), run_time=3)

        # PHASE 4: CLEANUP
        self.remove(equation)      # instant, no animation
        self.wait(1)
```

### Core Scene Methods (API Reference)

#### Mobject Management

```python
# Inside construct(); a, b, c are any mobjects
self.add(a, b)                       # add (later adds draw on top)
self.add_foreground_mobjects(c)      # always drawn above everything else
self.bring_to_front(a)               # move to top of draw order
self.bring_to_back(b)                # move to bottom
self.remove(a)                       # remove instantly
self.replace(b, c)                   # swap one mobject for another in place
self.clear()                         # remove everything

n = len(self.mobjects)               # top-level mobjects
top = self.get_top_level_mobjects()
family = self.get_mobject_family_members()   # flattened, with submobjects
```

#### Animation Control

```python
# play(*animations, subcaption=None, subcaption_duration=None, subcaption_offset=0, **kwargs)
# Extra kwargs (run_time, rate_func, lag_ratio, ...) apply to every animation in the call.
self.play(FadeIn(a), FadeIn(b))                   # parallel
self.play(FadeIn(c), run_time=2, rate_func=linear)
self.play(LaggedStart(FadeOut(a), FadeOut(b), lag_ratio=0.3))
self.play(c.animate.shift(UP), subcaption="Lift")  # .srt subtitle written next to the video

self.wait(1.0)                                    # hold for 1 s (one animation in -n counting)
self.wait(0.5, frozen_frame=False)                # keep updaters running during the wait
self.pause(0.5)                                   # wait with a frozen frame
self.wait_until(lambda: c.get_y() > 0, max_time=2)

t = self.time                                     # seconds of scene time so far
```

`self.add_sound("click.wav", time_offset=0)` mixes audio into the output; the path is resolved against `assets_dir`.

#### Section Management (Video Chapters)

```python
self.next_section("Introduction")
self.play(Create(a))
self.next_section("Main content")
self.play(Create(b))
self.next_section("Skipped while iterating", skip_animations=True)
self.play(Create(c))
```

Render with `--save_sections` to also get one video per section (named like `MyScene_0001_Main-content.mp4`; skipped sections write none) and a JSON index; read file names from that JSON's `video` field. `section_type=` takes a `DefaultSectionType` (NORMAL by default) for presentation tools.

#### Interactive Editing (OpenGL)

`self.interactive_embed()` drops into an IPython shell with the live window (OpenGL renderer, not headless). There is no public rerun API to call from scene code; re-run the command instead.

### Specialized Scene Classes

#### MovingCameraScene (Dynamic Frame Control)

```python
from manim import *

class MyMovingScene(MovingCameraScene):
    def construct(self):
        self.camera.frame.save_state()

        axes = Axes(x_range=[-1, 10], y_range=[-2, 2])
        graph = axes.plot(lambda x: np.sin(x), x_range=[0, 3 * PI], color=BLUE)
        dot = Dot(axes.i2gp(graph.t_min, graph), color=ORANGE)
        self.add(axes, graph, dot)

        # Zoom in on the dot
        self.play(self.camera.frame.animate.scale(0.5).move_to(dot))

        # Follow the dot while it moves along the graph
        def follow(frame):
            frame.move_to(dot.get_center())

        self.camera.frame.add_updater(follow)
        self.play(MoveAlongPath(dot, graph, rate_func=linear), run_time=3)
        self.camera.frame.remove_updater(follow)

        # Back to the saved view
        self.play(Restore(self.camera.frame))
```

The updater goes on the **frame**, not on the dot: the frame is what has to move.

#### ThreeDScene (3D Rendering + Camera Control)

```python
from manim import *

class My3DScene(ThreeDScene):
    def construct(self):
        # phi: angle from +z (0 = looking straight down), theta: rotation about z
        self.set_camera_orientation(phi=75 * DEGREES, theta=-45 * DEGREES, zoom=1.0)

        axes = ThreeDAxes()
        sphere = Surface(
            lambda u, v: np.array([
                1.5 * np.cos(u) * np.cos(v),
                1.5 * np.cos(u) * np.sin(v),
                1.5 * np.sin(u),
            ]),
            u_range=[-PI / 2, PI / 2],
            v_range=[0, TAU],
            checkerboard_colors=[RED_D, RED_E],
            resolution=(15, 32),
        )
        self.add(axes, sphere)

        # 2D overlay that ignores the 3D camera
        title = Text("3D Visualization", font_size=36).to_corner(UL)
        self.add_fixed_in_frame_mobjects(title)

        # Ambient rotation runs during the following play/wait calls
        self.begin_ambient_camera_rotation(rate=0.2)    # radians per second about theta
        self.wait(1)
        self.stop_ambient_camera_rotation()

        # Animated camera move
        self.move_camera(phi=45 * DEGREES, theta=30 * DEGREES, run_time=2)

        # "Illusion" rotation wobbles the view instead of orbiting
        self.begin_3dillusion_camera_rotation(rate=2)
        self.wait(1)
        self.stop_3dillusion_camera_rotation()

        # Cairo light source
        self.renderer.camera.light_source.move_to(3 * IN)
```

#### ZoomedScene (Picture-in-Picture Zoom)

```python
from manim import *

class MyZoomedScene(ZoomedScene):
    def __init__(self, **kwargs):
        super().__init__(
            zoom_factor=0.3,               # size of the zoom frame relative to the scene frame
            zoomed_display_height=1,
            zoomed_display_width=6,
            image_frame_stroke_width=20,
            zoomed_camera_config={"default_frame_stroke_width": 3},
            **kwargs,
        )

    def construct(self):
        dot = Dot().shift(UL * 2)
        image = ImageMobject(np.uint8([[0, 100, 30, 200], [255, 0, 5, 33]]))
        image.height = 7
        self.add(image, dot)

        frame = self.zoomed_camera.frame
        zoomed_display = self.zoomed_display
        frame.move_to(dot).set_color(PURPLE)
        zoomed_display.display_frame.set_color(RED)
        zoomed_display.shift(DOWN)

        self.activate_zooming()
        self.play(self.get_zoomed_display_pop_out_animation())
        self.play(frame.animate.shift(2.5 * DOWN))
        self.play(self.get_zoomed_display_pop_out_animation(), rate_func=lambda t: smooth(1 - t))
```

#### LinearTransformationScene (Linear Algebra Visualizations)

```python
from manim import *

class MyLinearScene(LinearTransformationScene):
    def __init__(self, **kwargs):
        super().__init__(show_coordinates=True, leave_ghost_vectors=True, **kwargs)

    def construct(self):
        v = self.add_vector([1, 2], color=YELLOW)   # animated by default
        matrix = [[1, 1], [-1, 1]]                  # rows; columns are where i-hat and j-hat land
        self.apply_matrix(matrix)                   # moves plane, basis vectors, and v
        self.wait()
        self.apply_nonlinear_transformation(
            lambda p: p + np.array([np.sin(p[1]), np.sin(p[0]), 0])
        )
```

`LinearTransformationScene` draws the grid and the basis vectors i-hat (green) and j-hat (red) for you. Mobjects meant to move with the plane go through `add_vector`, `add_transformable_mobject`, or `add_moving_mobject`; anything added with plain `self.add` stays put.

### Scene Inheritance Chain

```
Scene
├── MovingCameraScene         (camera.frame can move and zoom)
│   └── ZoomedScene           (picture-in-picture, uses MultiCamera)
├── ThreeDScene               (ThreeDCamera: phi/theta/gamma, ambient rotation)
│   └── SpecialThreeDScene    (preset 3D camera and lighting)
└── VectorScene               (vector helpers)
    └── LinearTransformationScene  (grid + basis vectors + apply_matrix)
```

### Best Practices: Scene Organization

✅ **DO:**

```python
from manim import *

class WellOrganizedScene(Scene):
    def setup(self):
        self.theme_colors = {"primary": BLUE, "secondary": GREEN, "accent": YELLOW}

    def construct(self):
        self.intro_sequence()
        self.main_demonstration()
        self.conclusion()

    def intro_sequence(self):
        title = Text("Chapter 1")
        self.play(Write(title))
        self.wait()
        self.play(FadeOut(title))

    def main_demonstration(self):
        shapes = self.create_shapes()
        self.play(Create(shapes))

    def create_shapes(self):
        """Factory: creation separated from animation."""
        return VGroup(
            Circle(color=self.theme_colors["primary"]),
            Square(color=self.theme_colors["secondary"]),
        ).arrange(RIGHT, buff=1)

    def conclusion(self):
        self.play(*[FadeOut(m) for m in self.mobjects])
```

❌ **DON'T:** put hundreds of lines of interleaved creation and animation in one `construct()`. Split into helper methods (as above) or into several scenes rendered together with `-a`.

### Scene Performance Optimization

- **One `add` call**: `self.add(*mobs)` takes any number of mobjects.
- **Cache heavy computation**: compute data once (in `setup()` or before the timeline), not inside updaters.
- **Updaters cost per frame**: remove them (`remove_updater(f)` / `clear_updaters()`) when finished.
- **Curve detail**: `ParametricFunction(..., t_range=[a, b, step])` and `Surface(..., resolution=(u, v))` set sample counts; lower them where detail is invisible.
- **`ReplacementTransform` vs `Transform`**: same cost; the difference is which object remains in the scene afterward (the target vs the source).
- **Skip work while iterating**: `-n`, `next_section(skip_animations=True)`, `-s`, or `--dry_run`.
- **Encoding**: `--max-inflight-encoders 4` overlaps encoding with rendering on multicore machines.

### Scene Debugging Techniques

```python
from manim import *

class DebugIndices(Scene):
    def construct(self):
        eq = MathTex(r"e^{i\pi} + 1 = 0")
        self.add(eq)
        # Label every glyph of the first tex part with its index
        self.add(index_labels(eq[0], label_height=0.15, color=YELLOW))
```

- `index_labels(mob)` shows submobject indices, the fastest way to find which glyph to color or transform.
- `manim -v debug scene.py MyScene` logs every step; `--log_to_file` keeps it.
- `manim -s ...` (last frame) checks composition without encoding video.
- `config.enable_wireframe = True` (OpenGL) shows meshes.
- On an exception, the partial movie files up to the failing animation stay in `partial_movie_files/`; render with `-n` up to just before the failure to inspect the last good state.

### Common Scene Anti-Patterns & Fixes

| Problem | Symptom | Solution |
|---------|---------|----------|
| **Late binding** | Updaters in a loop all use the last loop value | Bind it: `lambda m, dt, i=i: ...` *(Typical symptom: "everything rotates the same way")* |
| **Mutating before `play()`** | Object jumps to its final state | Mutating calls (`shift`, `set_color`) apply immediately; put them behind `.animate` inside `play()` *(Typical symptom: animation appears to jump)* |
| **Wrong transform** | Points scramble during a morph | `TransformMatchingTex` / `TransformMatchingShapes` / `FadeTransform` *(Typical symptom: equations smear into each other)* |
| **Leftover updaters** | Scene slows; things keep moving | `mob.remove_updater(f)` or `mob.clear_updaters()` *(Typical symptom: removed-then-re-added mobjects still drift)* |
| **Z-order issues** | Objects in the wrong layer | `mob.set_z_index(n)` (higher draws on top) or `self.add_foreground_mobjects(...)` *(Typical symptom: text disappears behind shapes)* |
| **Stale cache** | Edits seem ignored | `manim cache clear scene.py MyScene` or `--disable_caching` *(Typical symptom: edits not reflected in output)* |
| **LaTeX error** | `ValueError: latex error converting to dvi` | Read the `.log` in `media/Tex/` (left there when compilation fails) |

### Anti-Pattern Index (single lookup)

Use this section when you hit an error mid-render:

- **LaTeX failures** → see *LaTeX Failure Recovery Protocol* in Troubleshooting
- **Transform failures** → see *Transform Failure Recovery Protocol* in Troubleshooting
- **Updater leaks** → follow *Updater Lifecycle Protocol* (remove the updater before removing the mobject)

# Complete Mobject SDK Reference

## Mobject Architecture Deep Dive

### Full Hierarchy Tree (from the v0.22.1 class MROs)

```
Mobject
├── VMobject                      (cubic Bézier paths; stroke + fill)
│   ├── TipableVMobject
│   │   ├── Arc → Circle → Dot (LabeledDot, AnnotationDot), Ellipse, Annulus
│   │   │   ├── AnnularSector → Sector
│   │   │   └── ArcBetweenPoints → CurvedArrow
│   │   └── Line → Arrow → Vector, DoubleArrow
│   │            DashedLine, TangentLine, NumberLine, Underline
│   ├── Polygram → Polygon → Rectangle → Square, RoundedRectangle → SurroundingRectangle → BackgroundRectangle
│   │            │          Star
│   │            └── RegularPolygram → RegularPolygon → Triangle
│   ├── Angle → RightAngle;  Elbow;  TracedPath;  DashedVMobject
│   ├── ParametricFunction → FunctionGraph;  ImplicitFunction
│   ├── SVGMobject
│   │   ├── Text, MarkupText                    (Pango)
│   │   ├── SingleStringMathTex → MathTex → Tex (LaTeX)
│   │   └── Typst → MathTypst                    (Typst, optional extra)
│   ├── VMobjectFromSVGPath → Brace
│   ├── DecimalNumber → Integer;  Matrix;  Code
│   ├── GenericGraph → Graph, DiGraph            (networkx layouts)
│   └── VGroup
│       ├── Axes (+ CoordinateSystem) → NumberPlane, ThreeDAxes, BarChart
│       ├── Table → MathTable, IntegerTable, DecimalTable
│       ├── Paragraph;  Cross;  VectorField → ArrowVectorField, StreamLines
│       ├── Surface → Sphere → Dot3D;  Cone;  Cylinder → Line3D → Arrow3D;  Torus
│       └── Cube → Prism
├── Group                         (any mobjects, e.g. images + vectors)
├── AbstractImageMobject → ImageMobject
├── PMobject → Mobject1D → PointCloudDot   (point clouds)
└── ValueTracker                  (invisible number holder)
```

Notes: `Tex` subclasses `MathTex` (text mode instead of math mode). `ImageMobject` is not a `VMobject`, so it cannot go in a `VGroup`; use `Group`. 3D solids are `VGroup`s of surface patches.

### VMobject Internal Data Structure

```python
from manim import *

class PointsLayout(Scene):
    def construct(self):
        c = Circle()
        # points is a flat (4 * n_curves, 3) float array: each consecutive block of
        # 4 rows is one cubic Bézier [anchor, handle, handle, anchor]
        assert c.points.shape == (4 * c.get_num_curves(), 3)   # Circle: 8 curves -> (32, 3)
        first_curve = c.points[0:4]
        assert np.allclose(first_curve[3], c.points[4])        # curves connect end-to-start

        path = VMobject()
        path.set_points_as_corners([LEFT, UP, RIGHT])           # 2 straight curves
        assert path.get_num_curves() == 2
        self.add(c, path.set_color(YELLOW))
```

Style lives on the mobject as arrays: `get_stroke_color()`, `get_stroke_width()`, `get_fill_color()`, `get_fill_opacity()`. Children are in `mob.submobjects`.

### Core VMobject Methods (Essential API)

#### Point Manipulation (Advanced)

```python
path = VMobject(color=YELLOW)
path.start_new_path(LEFT * 3)
path.add_line_to(LEFT * 2 + UP)
path.add_quadratic_bezier_curve_to(LEFT + UP * 2, ORIGIN)        # (handle, end)
path.add_cubic_bezier_curve_to(RIGHT + UP, RIGHT * 2 + DOWN, RIGHT * 3)   # (handle1, handle2, end)
path.add_smooth_curve_to(RIGHT * 3 + UP * 2)

poly = VMobject().set_points_as_corners([LEFT, UP, RIGHT, LEFT])  # closed polyline
smooth = VMobject().set_points_smoothly([LEFT, UP, RIGHT, DOWN])  # smooth through points
poly.append_points(np.array([RIGHT, RIGHT, RIGHT * 2, RIGHT * 2]))  # one more raw curve (4 points)
poly.insert_n_curves(10)              # subdivide (more points, same shape)

mid = path.point_from_proportion(0.5)     # point halfway along the arc length
frac = path.proportion_from_point(path.points[-1])
length = path.get_arc_length()
n = path.get_num_curves()
path.make_smooth()                        # re-fit handles for smoothness
sub = path.get_subcurve(0.25, 0.75)       # new VMobject: the middle half

# Instant copying of shape/style
b.match_points(a)     # take a's points
b.become(a)           # take a's points, style, and submobjects
self.add(path)
```

#### Submobject Management

```python
group = VGroup(Circle(), Square(), Triangle(), Star())   # VMobjects only
mixed = Group(Circle(), ImageMobject(np.uint8([[0, 255]])))   # anything

for i, sub in enumerate(group):          # iterate children
    sub.set_color([RED, GREEN, BLUE, YELLOW][i])

first, last = group[0], group[-1]
middle = group[1:3]                      # slicing returns a VGroup
group.add(Dot())                         # append (drawn on top)
group.add_to_back(Square(side_length=4)) # prepend (drawn first, underneath)
group.remove(first)

group.arrange(RIGHT, buff=0.3).scale(0.6)   # transforms apply to the whole family
family = group.get_family()              # group + all descendants, flattened
self.add(group)
```

### Z-Ordering & Layer Management

```python
background, content, overlay = Square(4).set_fill(GREY, 1), Circle().set_fill(BLUE, 1), Text("Top")

# Method 1: z_index (higher draws on top; ties fall back to add order)
background.set_z_index(0)
content.set_z_index(1)
overlay.set_z_index(10)

# Method 2: add order
self.add(background, content, overlay)   # later = in front

# Method 3: foreground layer and reordering
self.add_foreground_mobjects(overlay)
self.bring_to_front(content)
self.bring_to_back(background)
```

### Spatial Query & Transformation API

#### Geometry Inspection

```python
center = mob.get_center()           # bounding-box center
top, bottom = mob.get_top(), mob.get_bottom()
left, right = mob.get_left(), mob.get_right()
ur = mob.get_corner(UR)             # any bounding-box point: get_critical_point(direction)
zenith, nadir = mob.get_zenith(), mob.get_nadir()   # z extremes (3D)
start, end = mob.get_start(), mob.get_end()          # first and last path points

w, h, d = mob.width, mob.height, mob.depth           # properties
x, y, z = mob.get_x(), mob.get_y(), mob.get_z()

line = Line(LEFT, UP)
angle = line.get_angle()                 # Lines/Arrows: angle from +x
direction = line.get_unit_vector()
tangent_point = Circle().point_from_proportion(0.25)
```

#### Scaling & Stretching

```python
mob.scale(2.0)                          # uniform, about the center
mob.scale(2.0, about_point=ORIGIN)
mob.scale(0.8, about_edge=UR)           # UR corner stays fixed

mob.scale_to_fit_width(5.0)             # uniform: aspect ratio preserved
mob.width = 5.0                         # same (the property setter scales uniformly)
mob.scale_to_fit_height(3.0)

mob.stretch(2.0, dim=0)                 # x only (dim 0=x, 1=y, 2=z): distorts
mob.stretch_to_fit_width(5.0)           # distort to exact width
mob.stretch_to_fit_height(3.0)

mob.apply_matrix([[2, 0], [0, 0.5]])    # any linear map (2x2 or 3x3)
```

`scale()` takes a single number. For per-axis factors use `stretch` per dimension or `apply_matrix`.

`get_width()`, `get_height()`, `set_width()`, `set_height()` and similar `get_x`-style names that are not real methods still resolve through a generic attribute fallback but emit `DeprecationWarning: This method is not guaranteed to stay around`. Use the `width` / `height` / `depth` properties and the `scale_to_fit_*` / `stretch_to_fit_*` methods. Methods such as `get_bounding_box()` or `get_front()` do not exist at all.

#### Translation & Rotation

```python
mob.shift(RIGHT * 3)                    # move by a vector
mob.move_to(ORIGIN)                     # center to a point (or to another mobject)
mob.move_to(other, aligned_edge=LEFT)   # match other's left edge
mob.to_edge(UP, buff=0.5)
mob.to_corner(UL)
mob.center()

dot.next_to(mob, RIGHT, buff=MED_SMALL_BUFF)       # beside, with a gap
dot.next_to(mob, DOWN, aligned_edge=LEFT)          # below, left-aligned
dot.align_to(mob, UP)                              # same top edge, x unchanged

mob.rotate(PI / 4)                                 # about its center, axis OUT
mob.rotate(PI / 2, axis=UP)                        # 3D rotation about y
mob.rotate(TAU / 5, about_point=mob.get_corner(UL))

mob.flip()                              # rotate PI about UP: mirror left-right
mob.flip(RIGHT)                         # mirror top-bottom
```

#### Arrangement Utilities

```python
items = VGroup(*[Square(0.6) for _ in range(6)])

items.arrange(RIGHT, buff=0.5)                     # row
items.arrange(DOWN, buff=0.2, aligned_edge=LEFT)   # column, left-aligned
items.arrange_in_grid(rows=2, cols=3, buff=0.5)    # grid
items.arrange_in_grid(buff=(0.5, 0.2))             # rows/cols chosen automatically
items.sort(lambda p: p[0])                         # reorder by a point function (here x)
self.add(items.to_edge(DOWN))
```

### Color & Styling System

#### Color Specification Methods

```python
# Named constants: RED, BLUE, GREEN, YELLOW, WHITE, BLACK, GREY, PINK, ORANGE, PURPLE,
# GOLD, TEAL, MAROON, LIGHT_BROWN, DARK_BROWN, LIGHT_PINK, DARK_BLUE, PURE_RED, ...
# Shade variants run A (light) to E (dark): BLUE_A ... BLUE_E (BLUE == BLUE_C)
# Extra palettes: from manim.utils.color import XKCD, X11, SVGNAMES, DVIPSNAMES

a.set_color("#FF0000")                      # hex
b.set_color(ManimColor("#1a1a2e"))          # explicit ManimColor
c.set_fill(ManimColor.from_rgb((1.0, 0.0, 0.0)), opacity=0.5)
lighter = BLUE.lighter(0.3)                 # ManimColor helpers
mixed = interpolate_color(RED, BLUE, 0.5)
rgb = color_to_rgb(BLUE)                    # numpy array in [0, 1]
```

#### Stroke & Fill Control

```python
mob.set_fill(RED, opacity=0.5)
mob.set_fill(opacity=0.8)               # opacity only
mob.set_stroke(WHITE, width=2)
mob.set_stroke(width=0)                 # hide the outline
mob.set_opacity(0.5)                    # fill and stroke together
fill, alpha = mob.get_fill_color(), mob.get_fill_opacity()
stroke, sw = mob.get_stroke_color(), mob.get_stroke_width()

mob.set_style(
    stroke_color=WHITE, stroke_width=2,
    fill_color=BLUE, fill_opacity=0.7,
    background_stroke_color=BLACK,       # a stroke drawn behind the fill (outline for text over busy backgrounds)
    background_stroke_width=3,
)
VGroup(a, b, c).set_style(fill_opacity=0.6, stroke_width=1)   # applies to the family
```

#### Gradient & Pattern Techniques

```python
line = Line(LEFT * 3, RIGHT * 3, stroke_width=12)
line.set_color([RED, BLUE])                        # a list of colors makes a gradient
row = VGroup(*[Dot() for _ in range(8)]).arrange(RIGHT)
row.set_color_by_gradient(RED, YELLOW, GREEN, BLUE)  # spread across submobjects

sphere = Sphere(resolution=(12, 24))
sphere.set_fill_by_checkerboard(RED, BLUE, opacity=0.8)     # Surfaces only

spiral = np.linspace(0.3, 2.5, 16)
ring = VGroup(*[Dot(radius=0.15).move_to(r * np.array([np.cos(3 * r), np.sin(3 * r), 0])) for r in spiral])
ring.set_submobject_colors_by_radial_gradient(ORIGIN, radius=2.5, inner_color=YELLOW, outer_color=RED)
self.add(line.to_edge(UP), row, ring)
```

For color by height on a 3D surface use `Surface.set_fill_by_value(axes=axes, colorscale=[BLUE, GREEN, RED], axis=2)`; for graphs use `axes.plot(f, colorscale=[...])`. There is no general per-point color function on 2D VMobjects.

### LaTeX & Text Rendering

#### Text Class (Plain Text via Pango)

```python
title = Text("Hello World", font_size=48)
subtitle = Text("Subheading", font_size=24, color=GREY_A)
styled = Text("Bold and Italic", weight=BOLD, slant=ITALIC)
mono = Text("Monospace", font="DejaVu Sans Mono")      # any installed font family

# Per-substring color, font, weight, slant, gradient
fancy = Text("Hello World", t2c={"World": RED}, t2w={"Hello": BOLD}, t2s={"World": ITALIC})
grad = Text("Gradient", gradient=(RED, YELLOW, GREEN))

# Indexing skips whitespace: "Hello World" has 10 glyphs, World is [5:10]
hello = Text("Hello World")
hello[5:10].set_color(RED)

spaced = Text("First line\nSecond line", line_spacing=1.5, font_size=24)
para = Paragraph("Left aligned", "second line", alignment="left")   # alignment lives on Paragraph
self.add(VGroup(title, subtitle, styled, mono, fancy, grad, hello, spaced, para).arrange(DOWN).scale(0.5))
```

`Text` has no `underline` / `strike` / `alignment` keywords; use `MarkupText` tags for underline and strikethrough and `Paragraph` for alignment. `manimpango.list_fonts()` lists the fonts Pango can see; `register_font("path.ttf")` (context manager) loads a font file temporarily.

#### MarkupText (Pango Markup)

```python
rich = MarkupText(
    '<span foreground="red">Red</span> <span foreground="#58C4DD" weight="bold">Blue Bold</span>'
)
tags = MarkupText(
    "<b>Bold</b> <i>Italic</i> <u>Underline</u> <s>Strike</s> "
    "<big>big</big> <small>small</small> H<sub>2</sub>O x<sup>2</sup> <tt>mono</tt>"
)
spans = MarkupText(
    '<span font_family="DejaVu Serif">Serif</span> '
    '<span size="x-large">Large</span> <span fgalpha="50%">Faded</span> '
    '<span underline="double">Double</span>'
)
gradient = MarkupText('<gradient from="RED" to="YELLOW">Gradient</gradient>')   # Manim extension
self.add(VGroup(rich, tags, spans, gradient).arrange(DOWN).scale(0.5))
```

Valid markup is Pango's: `<b> <i> <u> <s> <big> <small> <sub> <sup> <tt>` plus `<span ...>` with attributes such as `foreground`, `background`, `font_family`, `size`, `weight`, `style`, `fgalpha`, `underline`, `strikethrough`. Tags like `<alpha=...>` or `<size+2>` are parse errors. Escape a literal `<` as `&lt;`. Manim's own `<color col="...">` still works but is deprecated in favor of `<span foreground="...">`.

#### MathTex & Tex (LaTeX)

```python
equation = MathTex(r"\int_0^\infty e^{-x}\,dx = 1")          # math mode (align* environment)
inline = Tex(r"This equation $E=mc^2$ appears in text")       # text mode
bracket = MathTex(r"\left[ \begin{array}{cc} a & b \\ c & d \end{array} \right]")

# Multi-line: MathTex already wraps in align*, so use & and \\ directly
multiline = MathTex(r"f(x) &= \int_0^T g(t)\,dt \\", r"&= \sum_{n=0}^\infty a_n x^n")

# Coloring parts: split into separate strings, then index the parts...
parts = MathTex("x^2", "+", "y^2", "=", "z^2")
parts[0].set_color(BLUE)          # x^2
parts[2].set_color(GREEN)         # y^2
parts[4].set_color(RED)           # z^2

# ...or isolate substrings and color by tex
iso = MathTex(r"a^2 + b^2 = c^2", substrings_to_isolate=["a", "b", "c"])
iso.set_color_by_tex("b", ORANGE)
mapped = MathTex(r"F = m a", tex_to_color_map={"F": YELLOW, "m": BLUE})

under = MathTex(r"\underbrace{a+b+c}_{\text{sum}}")
over = MathTex(r"\overbrace{x^2 + y^2}^{\text{Pythagorean}}")
frac = MathTex(r"\frac{d}{dx} f(x)")
pm = MathTex(r"\begin{pmatrix} 1 & 0 \\ 0 & 1 \end{pmatrix}")
self.add(VGroup(equation, inline, multiline, parts, iso, mapped, under, pm).arrange(DOWN).scale(0.45))
```

A single-string `MathTex` has one part: `MathTex("x^2 + y^2")[0]` is the whole formula and its glyphs are `[0][i]`. Index glyphs with `index_labels(eq[0])` (see Debugging).

#### Advanced LaTeX Techniques

```python
cases = MathTex(r"f(x) = \begin{cases} 1 & x \ge 0 \\ 0 & x < 0 \end{cases}")
summation = MathTex(r"\sum_{i=1}^{n} i = \frac{n(n+1)}{2}")
product = MathTex(r"\prod_{k=0}^\infty (1 + a_k)")
contour = MathTex(r"\oint_C \vec{F} \cdot d\vec{r}")

# Equation number placed by hand (\tag needs a numbered environment; position it instead)
eq = MathTex(r"E = mc^2")
tag = MathTex(r"(1)").next_to(eq, RIGHT, buff=2)

# Custom template: extra packages and macros
template = TexTemplate()
template.add_to_preamble(r"\usepackage{amssymb}")
template.add_to_preamble(r"\newcommand{\R}{\mathbb{R}}")
reals = MathTex(r"f: \R^n \to \R", tex_template=template)

# Ready-made templates: TexTemplateLibrary.ctex (CJK), TexFontTemplates.* (fonts).
# Each needs its LaTeX package installed (libertine, for example, is in texlive-fonts-extra).
serif = Tex(r"Latin Modern typewriter", tex_template=TexFontTemplates.latin_modern_tw)
self.add(VGroup(cases, summation, product, contour, VGroup(eq, tag), reals, serif).arrange(DOWN).scale(0.5))
```

A LaTeX error raises `ValueError: latex error converting to dvi`, and the failing `.tex` and `.log` stay in `media/Tex/`. See the LaTeX Failure Recovery Protocol.

#### Typst (no TeX install needed)

```python
# pip install "manim[typst]"
doc = Typst("Hello *Typst*: $sum_(k=1)^n k = (n(n+1))/2$")
math = MathTypst("integral_0^oo e^(-x) dif x = 1")
self.add(VGroup(doc, math).arrange(DOWN))
```

#### Code Listings

```python
listing = Code(
    code_string="def square(x):\n    return x * x\n",
    language="python",
    formatter_style="monokai",
    background="window",          # or "rectangle"
    add_line_numbers=True,
)
self.add(listing)
```

0.20+ `Code` takes `code_string=` or `code_file=` (the old `code=` / `insert_line_no=` / `style=` keywords are gone).

## Axes, Graphs & Plotting

```python
from manim import *

class GraphingTour(Scene):
    def construct(self):
        ax = Axes(
            x_range=[-1, 7, 1], y_range=[-2, 2, 1],    # [min, max, tick step]
            x_length=10, y_length=5,
            axis_config={"include_numbers": True, "font_size": 24},
            tips=False,
        )
        labels = ax.get_axis_labels(x_label="x", y_label="f(x)")

        sin_graph = ax.plot(np.sin, x_range=[0, 2 * PI], color=BLUE)
        parabola = ax.plot(lambda x: 0.1 * (x - 3) ** 2 - 1, color=GREEN)
        sin_label = ax.get_graph_label(sin_graph, r"\sin x", x_val=PI / 2, direction=UP)

        area = ax.get_area(sin_graph, x_range=(0, PI), color=BLUE, opacity=0.3)
        riemann = ax.get_riemann_rectangles(parabola, x_range=[0, 6], dx=0.5, fill_opacity=0.4)

        # Coordinates <-> scene points
        p = ax.c2p(PI / 2, 1)                       # coords_to_point
        x_back = ax.p2c(p)[0]                       # point_to_coords
        on_graph = ax.i2gp(PI, sin_graph)           # input_to_graph_point
        v_line = ax.get_vertical_line(on_graph, color=YELLOW)
        lines = ax.get_lines_to_point(ax.c2p(5, 1))
        dot = Dot(on_graph, color=YELLOW)

        # A dot that follows a ValueTracker along the curve
        t = ValueTracker(0)
        mover = always_redraw(lambda: Dot(ax.i2gp(t.get_value(), sin_graph), color=RED))

        self.play(Create(ax), Write(labels))
        self.play(Create(sin_graph), Create(parabola), Write(sin_label))
        self.play(FadeIn(area), Create(riemann))
        self.add(v_line, lines, dot, mover)
        self.play(t.animate.set_value(2 * PI), run_time=2, rate_func=linear)
```

```python
from manim import *

class MorePlots(Scene):
    def construct(self):
        plane = NumberPlane(x_range=[-4, 4], y_range=[-3, 3], background_line_style={"stroke_opacity": 0.4})
        circle = plane.plot_parametric_curve(
            lambda t: np.array([2 * np.cos(t), 2 * np.sin(t), 0]), t_range=[0, TAU], color=YELLOW
        )
        implicit = plane.plot_implicit_curve(lambda x, y: x**2 - y**2 - 1, color=RED)
        polar = PolarPlane(radius_max=1.5).scale(0.6).to_corner(UR)
        rose = polar.plot_polar_graph(lambda th: np.cos(3 * th), [0, TAU], color=PINK)

        chart = BarChart(values=[3, 5, 2, 4], bar_names=["A", "B", "C", "D"],
                         y_range=[0, 6, 2], x_length=4, y_length=3).to_corner(DL)
        self.add(plane, circle, implicit, polar, rose, chart)
        self.play(chart.animate.change_bar_values([4, 2, 5, 3]))

        field = ArrowVectorField(lambda p: np.array([-p[1], p[0], 0]) * 0.4,
                                 x_range=[-3, 3], y_range=[-2, 2])
        self.play(FadeOut(VGroup(plane, circle, implicit, polar, rose, chart)), FadeIn(field))
```

- `Axes.plot(f, x_range=[a, b, step])` samples `f`; pass `use_vectorized=True` when `f` accepts numpy arrays. Discontinuities: `discontinuities=[...]`, `dt=...`.
- Log scale: `Axes(y_axis_config={"scaling": LogBase()})`.
- `NumberLine(x_range=[0, 10, 1], include_numbers=True)`, `ComplexPlane()` (`n2p` / `p2n`), `ThreeDAxes()` with `plot_surface`.
- `Graph(vertices, edges, layout="circular" | "spring" | "tree" | ..., labels=True)` draws networks; `DiGraph` for arrows.
- `Table([["a", "b"], ["c", "d"]], row_labels=[...], col_labels=[...])`, `MathTable`, `Matrix([[1, 2], [3, 4]])`.

---

### Updater System (Real-Time Dynamics)

#### Basic Updaters

```python
from manim import *

class BasicUpdater(Scene):
    def construct(self):
        dot = Dot(LEFT * 2)
        line = Line(ORIGIN, dot.get_center())

        def update_line(mob):
            mob.put_start_and_end_on(ORIGIN, dot.get_center())   # cheaper than become(Line(...))

        line.add_updater(update_line)
        self.add(dot, line)
        self.play(dot.animate.shift(RIGHT * 4 + UP))   # line follows every frame
        line.remove_updater(update_line)               # same function object
```

#### Time-Based Updaters (dt parameter)

```python
from manim import *

class TimeUpdater(Scene):
    def construct(self):
        hand = Line(ORIGIN, RIGHT * 2)
        rate = PI                                      # radians per second

        def spin(mob, dt):                             # two parameters -> receives dt
            mob.rotate(rate * dt, about_point=ORIGIN)

        hand.add_updater(spin)
        self.add(hand)
        self.wait(2)                                   # a full turn; wait() runs updaters
        hand.clear_updaters()
```

#### ValueTracker Integration

```python
from manim import *

class TrackerDemo(Scene):
    def construct(self):
        theta = ValueTracker(0)
        arm = always_redraw(lambda: Line(
            ORIGIN, 2 * np.array([np.cos(theta.get_value()), np.sin(theta.get_value()), 0])
        ))
        readout = DecimalNumber(0, num_decimal_places=2).to_corner(UL)
        readout.add_updater(lambda m: m.set_value(theta.get_value()))

        self.add(arm, readout)
        self.play(theta.animate.set_value(TAU), run_time=3)
        self.play(theta.animate.increment_value(-PI))
        z = ComplexValueTracker(1 + 1j)                 # complex values: get_value() -> complex
        self.play(z.animate.set_value(-1 + 0.5j))
```

#### always_redraw() Pattern

```python
from manim import *

class RedrawDemo(Scene):
    def construct(self):
        dot1, dot2 = Dot(LEFT * 2, color=BLUE), Dot(RIGHT * 2, color=GREEN)
        link = always_redraw(lambda: Line(dot1.get_center(), dot2.get_center(), color=RED))
        box = always_redraw(lambda: SurroundingRectangle(VGroup(dot1, dot2), buff=0.2, color=YELLOW))
        self.add(dot1, dot2, link, box)
        self.play(dot1.animate.shift(UP), dot2.animate.shift(DOWN * 1.5))
```

`always_redraw(f)` rebuilds the mobject from `f()` every frame. That is simple and always correct, but it is the most expensive updater: for long scenes prefer an updater that edits the existing mobject.

#### Common Updater Use Cases

```python
from manim import *

class UpdaterCases(Scene):
    def construct(self):
        point = Dot(LEFT * 3)
        other = Dot(RIGHT * 3 + DOWN)

        # 1. Label that follows an object (the updater belongs on the label)
        label = MathTex("P").add_updater(lambda m: m.next_to(point, UP, buff=0.15))

        # 2. Live distance readout
        dist = always_redraw(lambda: MathTex(
            rf"d = {np.linalg.norm(point.get_center() - other.get_center()):.2f}"
        ).to_corner(UR))

        # 3. Trail drawing: TracedPath records a point function every frame
        trail = TracedPath(point.get_center, stroke_color=YELLOW, stroke_width=4)

        self.add(trail, point, other, label, dist)
        self.play(point.animate.shift(RIGHT * 3 + UP * 2), run_time=2)
        self.play(MoveAlongPath(point, Circle(radius=1.5)), run_time=2)
        fading = TracedPath(other.get_center, dissipating_time=0.5, stroke_color=BLUE)
        self.add(fading)
        self.play(other.animate.shift(LEFT * 2 + UP * 2))
```

#### Updater Pitfalls & Fixes

❌ **Common Bug: Late Binding**

```python
from manim import *

class LateBinding(Scene):
    def construct(self):
        dots = VGroup(*[Dot() for _ in range(5)]).arrange(RIGHT)

        # ❌ WRONG: every lambda sees the final i (4) when it runs
        # for i, d in enumerate(dots):
        #     d.add_updater(lambda m, dt: m.shift(UP * i * dt * 0.2))

        # ✅ FIX: bind the current value as a default argument
        for i, d in enumerate(dots):
            d.add_updater(lambda m, dt, i=i: m.shift(UP * i * dt * 0.2))

        self.add(dots)
        self.wait(1)
        dots.clear_updaters()     # clear_updaters() recurses into submobjects by default
```

❌ **Forgotten Updaters**

```python
from manim import *

class UpdaterCleanup(Scene):
    def construct(self):
        mob = Square()
        drift = lambda m, dt: m.shift(RIGHT * dt)
        mob.add_updater(drift)
        self.add(mob)
        self.wait(1)
        mob.remove_updater(drift)    # pass the same function object
        self.play(FadeOut(mob))
```

**Updater Lifecycle Protocol**: add the updater right before the animations that need it; remove it (`remove_updater(f)` / `clear_updaters()`) as soon as they finish and before removing the mobject; never add updaters inside updaters. `suspend_updating()` / `resume_updating()` pause temporarily. Animations suspend the animated mobject's own updaters by default (`suspend_mobject_updating=True`), so an object being animated and updated at once needs `suspend_mobject_updating=False`.

---

## Complete Animation Catalog

### Animation Classification System

All of these are importable from `manim` (verified against 0.22.1):

```
manim.animation
├── animation          Animation (base), Wait, Add, override_animation (decorator)
├── creation           Create, Uncreate, Write, Unwrite, DrawBorderThenFill, SpiralIn,
│                      ShowIncreasingSubsets, ShowSubmobjectsOneByOne, ShowPartial (abstract base),
│                      AddTextLetterByLetter, RemoveTextLetterByLetter, AddTextWordByWord,
│                      TypeWithCursor, UntypeWithCursor
├── fading             FadeIn, FadeOut (shift=, scale=, target_position=)
├── transform          Transform, ReplacementTransform, TransformFromCopy, ClockwiseTransform,
│                      CounterclockwiseTransform, MoveToTarget, ApplyMethod, ApplyFunction,
│                      ApplyMatrix, ApplyPointwiseFunction, ApplyComplexFunction,
│                      FadeToColor, ScaleInPlace, ShrinkToCenter, Restore, CyclicReplace, Swap,
│                      FadeTransform, FadeTransformPieces
├── transform_matching_parts  TransformMatchingShapes, TransformMatchingTex
├── movement           MoveAlongPath, Homotopy, SmoothedVectorizedHomotopy, ComplexHomotopy, PhaseFlow
├── rotation           Rotate (one rotation by an angle), Rotating (continuous turning, linear rate)
├── growing            GrowFromCenter, GrowFromEdge, GrowFromPoint, GrowArrow, SpinInFromNothing
├── indication         Indicate, Flash, Circumscribe, FocusOn, Wiggle, Blink, ApplyWave,
│                      ShowPassingFlash, ShowPassingFlashWithThinningStrokeWidth
├── composition        AnimationGroup, Succession, LaggedStart, LaggedStartMap
├── specialized        Broadcast (expanding rings)
├── numbers            ChangingDecimal, ChangeDecimalToValue
├── speedmodifier      ChangeSpeed (vary playback speed over the animation)
├── changing           AnimatedBoundary, TracedPath (a mobject, used like an updater)
└── updaters           UpdateFromFunc, UpdateFromAlphaFunc, MaintainPositionRelativeTo
```

```python
from manim import *

class CatalogSampler(Scene):
    def construct(self):
        sq, circ = Square(), Circle().shift(RIGHT * 3)
        self.play(DrawBorderThenFill(sq.set_fill(BLUE, 0.5)))
        self.play(TransformFromCopy(sq, circ))
        self.play(Indicate(sq), Flash(circ, color=YELLOW))
        self.play(Circumscribe(sq), Wiggle(circ, n_wiggles=4))
        self.play(Rotate(sq, PI / 2), FadeToColor(circ, RED))
        self.play(FadeOut(sq, shift=DOWN), FadeOut(circ, scale=0.5))

        a = MathTex("a", "+", "b", "=", "c")
        b = MathTex("c", "-", "b", "=", "a")
        self.play(Write(a))
        self.play(TransformMatchingTex(a, b))          # matching parts fly to their new places
        self.play(FadeOut(b))

        words = Text("Hello, Manim").scale(0.8)
        self.play(AddTextLetterByLetter(words))
        dots = VGroup(*[Dot() for _ in range(6)]).arrange(RIGHT)
        self.play(LaggedStartMap(GrowFromCenter, dots, lag_ratio=0.2))
        self.play(ChangeSpeed(dots.animate.shift(UP), speedinfo={0.3: 1, 0.4: 0.2, 1: 1}))

        sq2 = Square().save_state()
        sq2.generate_target()
        sq2.target.shift(DOWN).set_color(GREEN)
        self.play(MoveToTarget(sq2))
        self.play(Restore(sq2))
```

### Rate Functions Library

```python
from manim import *

class RateFunctionsDemo(Scene):
    def construct(self):
        # Exported by `from manim import *`:
        names = [linear, smooth, rush_into, rush_from, slow_into, double_smooth,
                 there_and_back, there_and_back_with_pause, running_start,
                 not_quite_there(smooth, 0.7), wiggle, lingering, exponential_decay]
        # Easing family (CSS-style), via the module:
        easing = [rate_functions.ease_in_out_sine, rate_functions.ease_out_bounce,
                  rate_functions.ease_in_back, rate_functions.ease_out_elastic,
                  rate_functions.ease_in_out_cubic, rate_functions.ease_in_expo]
        # Squeeze a rate into part of the animation: idle until 0.25, done at 0.75
        squished = squish_rate_func(smooth, 0.25, 0.75)

        dots = VGroup(*[Dot() for _ in names + easing + [squished]]).arrange(DOWN, buff=0.12).to_edge(LEFT)
        self.add(dots)
        # .animate(...) accepts animation kwargs; each dot gets its own rate function
        self.play(*[d.animate(rate_func=f).shift(RIGHT * 8)
                    for d, f in zip(dots, names + easing + [squished])], run_time=2)
```

- Rate functions map `t ∈ [0, 1]` to progress; `there_and_back` and `wiggle` return to the start.
- `ease_in_*`, `ease_out_*`, `ease_in_out_*` exist for `sine`, `quad`, `cubic`, `quart`, `quint`, `expo`, `circ`, `back`, `elastic`, `bounce`. They live in `rate_functions` and are not exported by `from manim import *`.
- Any `lambda t: ...` works: `rate_func=lambda t: smooth(1 - t)` plays an animation backwards.

### Animation Parameters Reference

```python
# Animation.__init__(mobject, lag_ratio=0.0, run_time=1.0, rate_func=smooth,
#                    reverse_rate_function=False, name=None, remover=False,
#                    suspend_mobject_updating=True, introducer=False, use_override=True)
```

- `run_time` seconds; `rate_func` progress curve; `lag_ratio` staggers submobjects (0 = together, 1 = one after another).
- `remover=True` removes the mobject at the end (FadeOut sets it); `introducer=True` adds it at the start (Create, FadeIn set it).
- `reverse_rate_function=True` plays the rate curve backwards.
- Composition: `AnimationGroup(*anims, lag_ratio=0, run_time=None)`, `Succession(*anims)` (lag_ratio=1), `LaggedStart(*anims, lag_ratio=0.05)`, `LaggedStartMap(AnimClass, group, lag_ratio=...)`.
- Keyword arguments passed to `play()` (`run_time=`, `rate_func=`, `lag_ratio=`) override each animation's own.

### Best Practices: Animation Design

✅ **DO:**

```python
from manim import *

SHORT_TIME, MED_TIME, LONG_TIME = 0.5, 1.0, 2.0        # consistent timing palette

class AnimationDesign(Scene):
    def construct(self):
        title = Text("Title").to_edge(UP)
        long_formula = MathTex(r"\sum_{n=1}^\infty \frac{1}{n^2} = \frac{\pi^2}{6}")
        a, b, c = Circle(), Square(), Triangle()
        VGroup(a, b, c).arrange(RIGHT, buff=1).next_to(long_formula, DOWN)

        self.play(Write(title), run_time=MED_TIME)
        self.wait(SHORT_TIME)
        self.play(Write(long_formula), run_time=LONG_TIME + 0.5)   # allow reading time
        self.wait(MED_TIME)
        self.play(LaggedStart(FadeIn(a), FadeIn(b), FadeIn(c), lag_ratio=0.2))   # related, staggered
        self.play(Transform(a, b.copy()), run_time=0.8)            # quick morph
```

❌ **DON'T:**

- Magic numbers everywhere (`run_time=1.237`, `run_time=0.892`).
- Eight unrelated `.animate` changes in one `play()`: the viewer cannot track any of them.
- Back-to-back `play()` calls for unrelated ideas with no `wait()` between them.

---

## Best Practices & Production Patterns

### Scene Organization Philosophy

**Single Responsibility Principle**: each scene demonstrates ONE concept clearly.

```python
from manim import *

class DerivativeDefinition(Scene):
    def construct(self):
        title = Text("The Derivative")
        definition = MathTex(r"f'(x) = \lim_{h \to 0} \frac{f(x+h)-f(x)}{h}")
        self.play(Write(title))
        self.wait()
        self.play(FadeOut(title), FadeIn(definition))
        self.wait(2)
```

❌ **BAD**: one `Everything` scene with intro, definitions, examples, proofs, and conclusion in 2000 lines. Split into scenes and render them together with `-a`, or use sections.

### Code Reusability Patterns

**Factory Functions:**

```python
from manim import *

def create_colored_shapes(color_scheme=(RED, GREEN, BLUE)):
    """Reusable shape factory (tuple default: never a mutable list)."""
    makers = [Circle, Square, Triangle]
    return VGroup(*[makers[i % 3]().set_fill(color, opacity=0.6) for i, color in enumerate(color_scheme)])

class FactoryScene(Scene):
    def construct(self):
        shapes1 = create_colored_shapes((RED, BLUE)).arrange(RIGHT)
        shapes2 = create_colored_shapes((GREEN, YELLOW)).arrange(RIGHT).next_to(shapes1, DOWN)
        self.play(Create(shapes1), Create(shapes2))
```

**Helper Classes:**

```python
from manim import *

class AnimationDirector:
    """Orchestrate recurring sequences."""
    def __init__(self, scene):
        self.scene = scene

    def introduce(self, mobjects, delay=0.2):
        self.scene.play(LaggedStart(*[FadeIn(m) for m in mobjects], lag_ratio=delay))

    def emphasize(self, mobject, wiggles=6):
        self.scene.play(Wiggle(mobject, n_wiggles=wiggles))

    def transition(self, old, new, style="transform"):
        if style == "transform":
            self.scene.play(Transform(old, new))
        elif style == "replace":
            self.scene.play(ReplacementTransform(old, new))
        elif style == "fade":
            self.scene.play(FadeOut(old), FadeIn(new))

class OrganizedScene(Scene):
    def construct(self):
        director = AnimationDirector(self)
        shapes = VGroup(Circle(), Square(), Triangle()).arrange(RIGHT)
        director.introduce(shapes)
        director.emphasize(shapes[0])
        director.transition(shapes[1], Circle().move_to(shapes[1]), style="fade")
```

### Performance Optimization Checklist

**Before Rendering:**

```
✓ Validate: --dry_run (or --format none) runs every animation without encoding
✓ Resolution: -ql while iterating, -qh/-qk only for the final render
✓ Caching: leave it on; unchanged animations are reused between runs
✓ Batch ops: VGroup.arrange() instead of manual positioning loops
✓ Detail: lower Surface resolution and plot sampling where it is invisible
✓ Updaters: prefer edits to the existing mobject over always_redraw for long scenes
✓ Precompute: expensive values once, outside updaters
✓ Encoding: --max-inflight-encoders 4 on multicore machines
```

**During Development:**

```bash
manim -ql -n 0,5 scene.py DevScene     # first six animations only
manim -ql -n 5,10 scene.py DevScene    # middle section
manim -sqh scene.py DevScene           # final frame composition at full resolution
```

### Quality Assurance Patterns

**Validation Tests:**

```python
import unittest
import numpy as np
from manim import *

class TestMyAnimations(unittest.TestCase):
    def test_circle_geometry(self):
        circle = Circle(radius=2.0)
        self.assertAlmostEqual(circle.width, 4.0)
        self.assertEqual(circle.get_fill_opacity(), 0.0)   # unfilled by default

    def test_positioning_accuracy(self):
        circle, square = Circle(), Square()
        square.next_to(circle, RIGHT, buff=0.5)
        gap = square.get_left()[0] - circle.get_right()[0]
        self.assertAlmostEqual(gap, 0.5, places=5)

    def test_scene_runs(self):
        class Tiny(Scene):
            def construct(self):
                self.play(Create(Square()), run_time=0.1)
        with tempconfig({"dry_run": True, "quality": "low_quality", "progress_bar": "none"}):
            Tiny().render()          # raises if the scene errors

if __name__ == "__main__":
    unittest.main()
```

Manim's own test suite compares rendered frames against stored control data with `manim.utils.testing.frames_comparison`; reuse it (it needs `pytest`) for pixel-level regression tests.

### Accessibility & Usability Considerations

**For Educational Content:**

- **Contrast and color**: never encode meaning in red vs green alone; pair color with position, shape, or a label. `BLUE_D`, `ORANGE`, `YELLOW`, `WHITE` on the default black read well.
- **Typography**: titles around `font_size=48`, body text 24–36; avoid text under ~20 at 480p.
- **Timing**: `self.wait(1.5–2)` after each new idea; `run_time` for `Write` roughly proportional to formula length.
- **Progressive disclosure**: reveal one step at a time; fade the previous step or dim it with `set_opacity(0.3)`.
- **Captions**: `self.play(..., subcaption="...")` or `self.add_subcaption(...)` writes an `.srt` next to the video.

### File Organization Standards

**Recommended Project Layout:**

```
project-root/
├── scenes/
│   ├── chapter1.py
│   ├── chapter2.py
│   └── shared/            # factories, palettes, helpers (import from scenes)
├── assets/                # images, audio, svg (set assets_dir)
├── tests/
│   └── test_scenes.py
├── manim.cfg              # project defaults
├── custom_template.tex    # optional, pass with --tex_template
├── pyproject.toml         # pin manim, e.g. manim==0.22.1
└── .gitignore
```

**.gitignore Template:**

```gitignore
# Manim output and caches
media/
outputs/
__pycache__/
*.py[cod]
.venv/
.DS_Store
```

---

## Troubleshooting Guide

### Common Errors & Solutions

**Error: `ValueError: latex error converting to dvi`**

```bash
manim checkhealth                         # latex and dvisvgm both found?
ls media/Tex/*.log                        # failing compile's log stays here
grep -n "^!" media/Tex/*.log | head       # first LaTeX error line
kpsewhich amsmath.sty libertine.sty       # is a package installed?
```

**LaTeX Failure Recovery Protocol**:
1. Read the first `!` line in the `.log` under `media/Tex/` (missing package, undefined control sequence, unbalanced braces).
2. Bisect the formula: split it into parts or comment out half, re-render with `-s`, repeat.
3. Missing package: install it (`texlive-latex-extra`, `texlive-science`, `texlive-fonts-extra`) or add it with `TexTemplate.add_to_preamble`.
4. If TeX itself is the problem, fall back to `MathTypst`/`Typst` (no TeX needed) or `Text` for that segment.
5. Confirm with `manim checkhealth`.

**Error: "Your installation does not support converting .dvi files to SVG"**: `dvisvgm` is missing or too old (needs 2.4+), or two parallel renders raced on one `media/Tex` cache. Install `dvisvgm`, or give each process its own `--media_dir`.

**Error: `Unicode` or glyph-count errors in `Text`**: since 0.21 Manim raises a clear error when rendered glyphs don't match the input characters, usually a font without those glyphs. Pick a font that covers the script (`font="Noto Sans CJK SC"`).

**Morph looks wrong (scrambled points)**

```python
from manim import *

class TransformFixes(Scene):
    def construct(self):
        a = MathTex("x^2", "+", "2x")
        b = MathTex("2x", "+", "x^2").shift(DOWN)
        self.add(a)
        self.play(TransformMatchingTex(a, b))                   # equations: match parts
        self.play(TransformMatchingShapes(b, Text("x² + 2x")))   # glyph-level match
        txt = self.mobjects[-1]
        self.play(FadeTransform(txt, Circle()))                  # unrelated objects: cross-fade
```

**Transform Failure Recovery Protocol**:
1. Equations: split into tex parts and use `TransformMatchingTex` (add `key_map={"a": "b"}` for renamed parts).
2. Text or mixed glyphs: `TransformMatchingShapes`.
3. Different kinds of object: `FadeTransform(source, target)`, or `FadeOut` + `FadeIn`.
4. Never call `align_data` / `align_points` by hand first: `Transform` already does it.

**Error: `TypeError: Mobject.__getattr__.<locals>.setter() got an unexpected keyword argument`** or **`DeprecationWarning: This method is not guaranteed to stay around`**: you called a generic `get_*` / `set_*` name that is not a real method (`set_width(..., stretch=True)`, `get_height()`). Use the property (`mob.width = 3`) or the real method (`stretch_to_fit_width`).

**Error: `ValueError: ... transparent ... mp4`**: `-t` needs `--format mov`, `webm`, or `auto`.

**Error: `No such option: '--dry-run'`** (or `-i`, `-g`, `-f`, `--flush_cache`, `--force_window`): pre-0.22 or hyphenated flag; see *What changed in 0.21–0.22*.

**Render too slow**

**Performance Recovery Protocol**:
1. Run `manim --dry_run` to validate scene logic without encoding.
2. Iterate at `-ql`, use `-n` and `next_section(skip_animations=True)` to skip finished parts.
3. Reduce `Surface` `resolution` and plot sampling where detail is invisible.
4. Replace `always_redraw` with updaters that edit the existing mobject.
5. Keep caching on; add `--max-inflight-encoders 4`.
6. Try `--renderer opengl` for heavy 3D.

### Rendering Artifacts

**Issue: Choppy or jittery motion**

- Raise the frame rate for the final render (`-qh` = 60 FPS, or `--fps 60`); `-ql` is 15 FPS by design.
- Use `rate_func=linear` for continuous motion that spans several `play()` calls; `smooth` decelerates at each boundary.
- Jagged curves: increase sampling (`t_range=[a, b, smaller_step]`, `Surface(resolution=...)`).

**Issue: Transparent background artifacts**

```bash
manim -t --format mov scene.py MyScene      # QuickTime Animation (qtrle, argb), lossless, large
manim -t --format webm scene.py MyScene     # VP9 with alpha, small
```

`-t` sets the transparent background for you; `config.background_opacity = 0` alone does not switch the output to an alpha-capable format.

---

## Quick Reference Cheat Sheet

### One-Liners for Common Tasks

```python
thing = Square(); obj1, obj2 = Circle(), Square()
a, b, c, d = (Dot() for _ in range(4))
line = Line(LEFT, RIGHT)

thing.center()                                   # center
obj2.align_to(obj1, LEFT)                        # align edges
thing.to_edge(DOWN, buff=0.5); thing.to_corner(UR)
VGroup(a, b, c).arrange(RIGHT, buff=0.3)         # row
VGroup(a, b, c, d).arrange_in_grid(2, 2)         # grid
line.set_color([RED, BLUE])                      # gradient along a path
self.play(FadeIn(a), FadeIn(b), FadeIn(c))       # parallel
self.play(FadeIn(d))                             # sequential: separate play()
self.play(LaggedStart(FadeOut(a), FadeOut(b), FadeOut(c), lag_ratio=0.2))
d.add_updater(lambda m, dt: m.shift(RIGHT * dt)) # dynamic update
self.wait(0.5); d.clear_updaters()
tracker = ValueTracker(0)
label = always_redraw(lambda: DecimalNumber(tracker.get_value()).to_corner(UL))
self.add(label)
self.play(tracker.animate.set_value(10))
```

### Essential Imports

```python
from manim import *     # brings in scenes, mobjects, animations, constants, colors, config

# Explicit imports (all valid names)
from manim import Scene, MovingCameraScene, ThreeDScene, Mobject, VMobject, VGroup, Group
from manim import Circle, Square, Triangle, Dot, Line, Arrow, Text, MathTex, Tex
from manim import Axes, NumberPlane, ValueTracker, always_redraw
from manim import PI, TAU, DEGREES, ORIGIN, UP, DOWN, LEFT, RIGHT, OUT, IN, UL, UR, DL, DR
from manim import SMALL_BUFF, MED_SMALL_BUFF, MED_LARGE_BUFF, LARGE_BUFF
from manim import RED, BLUE, GREEN, YELLOW, WHITE, BLACK, GREY, RED_A, RED_E
from manim import Create, Write, Unwrite, Uncreate, FadeIn, FadeOut, FadeTransform
from manim import Transform, ReplacementTransform, CyclicReplace, Rotate, Rotating, MoveAlongPath
from manim import Indicate, Flash, Wiggle, Circumscribe, AnimationGroup, Succession, LaggedStart
from manim import config, tempconfig, logger, rate_functions
# Angles are radians; DEGREES converts (45 * DEGREES). There is no RADIANS constant.
```

### Command-Line Cheatsheet

```bash
manim -pql scene.py SceneName                       # TEST RENDER (fastest)
manim -pqh scene.py SceneName                       # PRODUCTION 1080p60
manim -pqk scene.py SceneName                       # 4K60
manim -sqh scene.py SceneName                       # LAST FRAME as PNG
manim --format gif -qm scene.py SceneName           # GIF
manim -t --format webm scene.py SceneName           # TRANSPARENT BACKGROUND
manim -ql -n 0,15 scene.py SceneName                # RENDER A RANGE OF ANIMATIONS
manim -a -qh scene.py                               # ALL SCENES IN FILE
manim -o chapter1_intro scene.py IntroScene         # CUSTOM OUTPUT NAME (one scene)
manim cache clear scene.py SceneName                # CLEAR CACHE (force re-render)
manim -v debug scene.py SceneName                   # VERBOSE LOGGING
manim --dry_run scene.py SceneName                  # VALIDATE WITHOUT WRITING
manim --renderer opengl -l scene.py SceneName       # OPENGL LIVE WINDOW
manim -c custom.cfg -ql scene.py SceneName          # CUSTOM CONFIG FILE
manim --save_sections -qh scene.py SceneName        # ONE VIDEO PER SECTION
```

---

## Appendix: Full Documentation References

### Official Documentation Links

- **Main Docs**: https://docs.manim.community/en/stable/
- **Tutorials**: https://docs.manim.community/en/stable/tutorials_guides.html
- **Output settings tutorial**: https://docs.manim.community/en/stable/tutorials/output_and_config.html
- **Configuration guide**: https://docs.manim.community/en/stable/guides/configuration.html
- **Reference Manual**: https://docs.manim.community/en/stable/reference.html
- **Installation**: https://docs.manim.community/en/stable/installation.html
- **Example Gallery**: https://docs.manim.community/en/stable/examples.html
- **Changelog**: https://docs.manim.community/en/stable/changelog.html

### Key Reference Pages

- [`Scene`](https://docs.manim.community/en/stable/reference/manim.scene.scene.Scene.html)
- [`Mobject`](https://docs.manim.community/en/stable/reference/manim.mobject.mobject.Mobject.html)
- [`VMobject`](https://docs.manim.community/en/stable/reference/manim.mobject.types.vectorized_mobject.VMobject.html)
- [`Animation`](https://docs.manim.community/en/stable/reference/manim.animation.animation.Animation.html)
- [`ManimConfig`](https://docs.manim.community/en/stable/reference/manim._config.utils.ManimConfig.html)

### Community Resources

- **GitHub**: https://github.com/ManimCommunity/manim
- **Discord**: https://www.manim.community/discord/
- **Website**: https://www.manim.community/

### Contributing Guidelines

Fork the repository, branch, and open a pull request against `main`. The project uses `uv` for environments, `ruff` for formatting and linting, `pre-commit` hooks, type hints, docstrings with rendered examples, and `pytest` (including frame-comparison tests for rendering changes). See https://docs.manim.community/en/stable/contributing.html.

---

For copy-ready code from the official examples gallery, load the `manim-examples` skill.
