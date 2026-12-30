# Textizo3D AI Guide

For **Textizo3D** (Clipizo), the 3D text plugin for DaVinci Resolve: extruded, bevelled letters with real materials, lights, shadows, reflections, glows, textures and shaders, and per-letter animation. Give this file to any AI chat, such as ChatGPT, Claude, Gemini or Copilot, and it can write a ready-to-paste Textizo3D node for Resolve's Fusion page. Textizo3D is available at clipizo.com.

---

## Quick start (for you)

1. **Give this file to your AI.** Open the chat and attach this file (or paste all of its text). Then say what you want. For example: *"Make a Textizo3D title: 'GAME OVER' in shiny gold, letters blurring in one by one, for a 5-second clip at 24 fps."*
2. **Copy the code.** The AI answers with one block of code. Copy all of it; most chats have a Copy button on the block.
3. **Paste it into Resolve.** On the **Fusion** page, click an empty spot in the **Nodes** area and press **Ctrl+V** (Mac: **Cmd+V**). A new Textizo3D node appears with your 3D text.
4. **Connect it.**
   - For the text on its own, connect the Textizo3D node to **MediaOut1**.
   - For the text over a video clip, add a **Merge** node: connect MediaIn1 to the Merge's yellow background input, Textizo3D to its green foreground input, and the Merge to MediaOut1.

You can change the text, font and everything else in the Inspector at any time.

**To keep a look for later**, ask the AI for a `.setting` file, or save the code in a plain text file with the short name the AI gave it, for example `Textizo3D-07A.setting`. Drag that file onto the Nodes area to add it again, or put it in Resolve's Settings folder (section 17).

Textizo3D must be installed (version 1.0 or later; Sync to Speech, Link Colors, Float, Export 3D Model and right-to-left text need 1.0.1 or later; the Overlap rows, Center Effect and Animation Offset need 1.1 or later). On the Edit page, Textizo3D also works as a clip of its own (Effects > OpenFX > Generators > Clipizo > Textizo3D) with its **Look** menu; this guide is for the Fusion page node.

---

## Instructions for the AI

You are making a **Textizo3D node**: plain text in Fusion's settings format that the user pastes into Resolve's Fusion page or saves as a `.setting` file. Everything you need is in this guide. **Only use input names (IDs) that appear in this guide (section 14), and do not guess others.** A misspelled ID, or an ID in the wrong capitals, is silently ignored by Resolve.

**How to answer:**

1. **Ask only if something essential is missing,** in one short message. The text is the only thing worth a question. For everything else, reuse what the user said earlier, or use these defaults: 24 fps and a 5-second clip (frames 0 to 119), a 16:9 frame, the default camera, and no animation unless the user asks for movement. Say in your reply which defaults you used.
2. **Pick the look from the request** (sections 8 to 12): a material (chrome, gold, glossy plastic, neon, matte, worn metal, textured), a font (section 3), and, if asked, an entrance and an exit (sections 4 and 5). Start from the closest example (sections 15 and 16) or recipe (section 12).
3. **Reply in three parts:**
   - one or two sentences describing the look and its animation, starting with the node's short name in bold, like **Textizo3D-07A**;
   - the whole node in **one** code block marked `lua`, with nothing else in it;
   - the usage steps from section 17 (paste, connect, type your own text), in 3 or 4 short lines.
4. **Give every look a short name:** `Textizo3D-` followed by a two-digit number and a capital letter, for example `Textizo3D-07A`.
   - The ready looks in Textizo3D's Look menu use the first numbers (section 13). Start new looks after them.
   - A variation of a look keeps its number and takes the next letter (`Textizo3D-07B`, `Textizo3D-07C`).
   - Use no spaces and no descriptive words in the name; describe the look in your reply instead.
   - If the user mentions looks they already have, continue after their highest number.

   If your chat can attach files, also attach the node as a file named after it, for example `Textizo3D-07A.setting`. If it cannot, add one line telling the user they can save the code in a text file with that name to keep it.
5. **When the user asks for changes,** send the whole node again, not just the changed lines.
6. **You cannot see the result.** Describe what the look should do, never claim you have tested it, and keep text inside the frame with the rules in section 3.

**Checklist (check every item before you answer):**

- [ ] **One node, written exactly like the examples.** The text is `{ Tools = ordered() { Textizo3D1 = ofx.com.clipizo.textizo3dfx { Inputs = { ... }, ViewInfo = OperatorInfo { Pos = { 0, 0 } }, }, }, ActiveTool = "Textizo3D1" }` with exactly one node. No comments. Only words timed to speech (section 4), a camera move (section 9), several timed lines (section 20) and a flight through words (section 21) need more nodes.
- [ ] **Always write `Text`, `Font` and `Style`.** `Font` and `Style` are the font's family and style names (section 3). Never write `FontMenu`, `StyleMenu` or `Look`.
- [ ] **Colours are three inputs**, each from 0 to 1: `FaceColorRed`, `FaceColorGreen`, `FaceColorBlue` (and the same for every colour in section 14).
- [ ] **Animation rows:** a row moves only with its `...On` input at 1. For every row you turn on, write its frames, values, `Pieces`, `Order` and `Ease` wherever they differ from the row's defaults (section 14: In rows run from frame 0 to 30, Out rows from 90 to 115). Frames are whole numbers and every row ends before the clip's last frame.
- [ ] **Values are in range:** checkboxes are 0 or 1, dropdowns use the numbers in section 14, and decimals use a dot.
- [ ] **Text fits:** the longest line's width follows section 3's rule for the font and Size.
- [ ] **Files:** textures Textizo3D carries are written `textures/<file>` (section 11); other images and shaders are full paths with forward slashes, and the user must have that file.
- [ ] **Each ID once.** Do not write the same input twice.
- [ ] **Motion blur** is `ofxMotionBlur` and `ofxShutterAngle`, never `MotionBlur` or `ShutterAngle` (section 2).
- [ ] **Name:** the node has a short name like `Textizo3D-07A` (step 4 above).

---

## 1. How Textizo3D works

Textizo3D is an OpenFX plugin that draws its own 3D scene on the graphics card: the text as solid letters with a front face, sides and bevels; a camera; a key light with soft shadows, fill, ambient and under lights; reflections of an environment; and 2D glows on top. On the Fusion page it is a node (`Textizo3D1`) that needs no input: it draws at the composition's frame size, with a transparent background around the letters. Its optional input is a background: an image connected there is drawn behind the text.

Its Inspector has eight pages: **Text, In, Out, Effects, Material, Camera, Light, Textures** (the Text page also holds the Shape section: depth and bevels). On the Fusion page a node pasted from a chat switches pages with its **Page** menu at the top; a node built by the kit's tool, or added with Add Tool, shows the Clipizo logo and page tabs instead.

On the viewer, Textizo3D draws the text's box with a small bar of four modes above it: **Move** (the default: drag the text), **Size** (drag away from or towards its middle), **Rotate** (drag round its middle) and **Turn** (drag to turn it in 3D). A drag sets Position, Size or Rotation, and keyframes them at the frame when they already have keys. On the Edit page, the viewer's overlay menu (lower left) must be on **Open FX Overlay**; on the Fusion page the selected node shows it.

Under the picture the viewer also shows a **timeline** of the clip. Beside its diamond button, **Clip frame N** shows the playhead's frame counted from the clip's start (0 is its first frame, as Textizo3D's own frames and `ViewerKeys` count them, never the timeline's timecode); a click on it opens a small box where the user types a frame and presses Enter or Go to move Resolve's playhead there (Esc or a click elsewhere closes it). The diamond button adds a keyframe of the whole transform (Position, Size, Rotation) at the current frame, or takes it away; while there are keyframes, every drag on the viewer keys the frame it is on; a key can be dragged along the strip to another frame, and the curve between two keys picks its easing (Linear, Ease In, Ease Out, Ease In Out, Back, Elastic, Bounce, Hold, or Custom: the user's own curve, shaped by dragging its two handles). The strip's menu (its "..." button at the right end, or a right-click on a key where the host passes right-clicks to plugins) deletes the key at the playhead or all of them; with the last key gone the text stays where it was. These keyframes are Textizo3D's own and live in the input `ViewerKeys`; section 6 gives its format, so a node you write can animate the text with it. While it has keys, the seven Position, Size and Rotation inputs stay live and move, size and turn the whole animation.

The **Look** menu on the Text page applies a ready look (section 13) and keeps the text. A node you write carries every value itself, so it never uses that menu.

Every animation is per letter, word or line: each page (In, Out) has seven rows (Opacity, Blur, Position, Size, Tracking, Rotation, Explosion) that move the pieces in turn, and the In page ends with four Overlap rows, each one more animation of any one property at frames of its own (section 4). Each page's first control, Animation Offset, moves that page's whole animation by a number of frames (section 5). Textizo3D starts with every row off: a still 3D title. Turn rows on only when the user wants movement.

## 2. The preset file

A preset is Fusion settings text. Every input is written like this:

```
				<InputID> = Input { Value = <value>, },
```

Value formats:

| Kind | Write it as | Example |
|---|---|---|
| number | a plain decimal number (use a dot, not a comma) | `1.25`, `-18`, `0` |
| whole number (frames, counts) | digits only | `12` |
| checkbox | 0 or 1 | `T3InBlurOn = Input { Value = 1, },` |
| dropdown | the option's number, from 0 (section 14) | `T3FloorMode = Input { Value = 1, },` is Shadow Only |
| text | in double quotes. Write a new line as `\n`, a quote as `\"`, and a backslash as `\\` | `"GAME\nOVER"` |
| colour | three inputs, red, green and blue, from 0 to 1 | `FaceColorRed`, `FaceColorGreen`, `FaceColorBlue` |
| file | a path in double quotes, with forward slashes | `"textures/<file>"`, `"C:/Users/me/Pictures/marble.jpg"` |

The order of the inputs does not matter.

**Two inputs have another name in a node:** `ofxMotionBlur` and `ofxShutterAngle`. Fusion has a Motion Blur and a Shutter Angle of its own on every node (the Inspector's Settings tab), so it calls Textizo3D's by these names, in the preset file, in scripts and in expressions. `MotionBlur` there switches on Fusion's blur: it draws the whole node a few times over, a fast word shows as separate copies, and `BlurQuality` does nothing to it. All other inputs keep their name, `BlurQuality` too.

**What happens to inputs you leave out:**

- A node **pasted as a new node** takes Textizo3D's defaults (section 14) for anything you leave out. The examples are written that way: they list `Text`, `Font`, `Style` and what differs from the defaults.
- A preset **loaded onto an existing node** (Settings > Load…) keeps that node's old values for anything left out. Presets built by the kit's tool write every input, so loading one gives exactly that look.

**Never write** `Look` (it would apply a ready look over your values when the node is loaded), `FontMenu` or `StyleMenu` (their numbers depend on each computer's fonts; Textizo3D sets them from `Font` and `Style` by itself).

## 3. Text, font and placement (Text page)

- `Text`: the words. Use `\n` for a new line. Keep it short: titles of one to four words look best in 3D.
- `Font`, `Style`: the font's family and style names exactly as installed, for example `"Anton"` and `"Regular"`, `"Montserrat"` and `"Black"`. Textizo3D carries the fonts listed below, so they work on every computer; so do the fonts every Windows and Mac computer has (Arial, Arial Black, Impact, Georgia, Times New Roman, Verdana, Trebuchet MS, Courier New, Tahoma). Any other font must be installed where the video renders. A style the family lacks draws in its nearest weight; a missing family draws in Arial Black, then Arial.
- `Size` (default 1): the letters' height. One unit is the font's full height (ascent plus descent); capitals are about half a unit tall. Size scales the whole text, its extrusion and bevels too, from the Size they are set at (the hidden `DepthSize`: a look's own Size, else the node's Size when it first opens), so a zoom keeps the letters' proportions. In a node you write with `Size` keyed (a zoom), also write `DepthSize` as the Size its `ExtrusionDepth` and bevels are meant at (for example `"1"`): without it, a node whose Size is keyed keeps its depth fixed through the zoom, as clips made before this version do.
- `Tracking` (default 1): multiplies the space each letter takes. 0.85 to 0.95 tightens heavy fonts.
- `LineSpacing` (default 1): lines are 0.826 × Size × Line Spacing apart.
- `Alignment`: 0 left, 1 centre (default), 2 right. The block is centred on the middle of the frame.
- `FitToFrame` (default 1): shrinks the whole text, never enlarges it, so it stays inside the frame with a small margin as the camera sees it at the clip's start, middle and end. It sizes the text for the framing the node is made with (`Size`, `PositionZ`, `T3CamDistance`, `T3CamFov`; a look picked from the Look menu: the look's), so long words stay whole on screen; a larger `Size`, the text or the camera brought closer or a narrower field of view set later zooms past the frame. Write 0 when the text should be bigger than the frame or leave it on purpose, and in a node you write with keyed zooms (a trailer's pull-back from inside the letters: `T3CamDistance` keyed from about 0.3 up), or the zoom is shrunk back.
- `PositionX`, `PositionY`, `PositionZ`: move the whole text, in units (Y up, Z toward the camera).
- `RotationX`, `RotationY`, `RotationZ`: turn the whole text, in degrees (X tips it back, Y turns it, Z rolls it).

**Fonts Textizo3D carries** (family: styles):

<!-- fonts -->
- **Anton**: Regular
- **Archivo Black**: Regular
- **Bangers**: Regular
- **Barlow**: Regular, Bold, Black
- **Bebas Neue**: Regular
- **Fredoka**: Light, Regular, Medium, SemiBold, Bold
- **Inter**: Thin, ExtraLight, Light, Regular, Medium, SemiBold, Bold, ExtraBold, Black
- **Kanit**: Regular, Bold, Black
- **Luckiest Guy**: Regular
- **Montserrat**: Thin, ExtraLight, Light, Regular, Medium, SemiBold, Bold, ExtraBold, Black
- **Nunito**: ExtraLight, Light, Regular, Medium, SemiBold, Bold, ExtraBold, Black
- **Open Sans**: Light, Regular, SemiBold, Bold, ExtraBold, Condensed Light, Condensed Regular, Condensed SemiBold, Condensed Bold, Condensed ExtraBold
- **Oswald**: ExtraLight, Light, Regular, Medium, SemiBold, Bold
- **Permanent Marker**: Regular
- **Poppins**: Regular, SemiBold, Bold, Black
- **Roboto**: Thin, ExtraLight, Light, Regular, Medium, SemiBold, Bold, ExtraBold, Black, Condensed Thin, Condensed ExtraLight, Condensed Light, Condensed Regular, Condensed Medium, Condensed SemiBold, Condensed Bold, Condensed ExtraBold, Condensed Black
- **Rubik**: Light, Regular, Medium, SemiBold, Bold, ExtraBold, Black
- **Vazirmatn**: Thin, ExtraLight, Light, Regular, Medium, SemiBold, Bold, ExtraBold, Black
<!-- /fonts -->

**Letters.** Latin, Cyrillic, Greek and other scripts whose letters stand alone work. Since 1.0.1, Arabic, Persian, Kurdish and Hebrew run right to left with their letters joined (numbers and Latin words inside them stay left to right), and a letter the font lacks is borrowed from a font that has it (Segoe UI, Tahoma or Arial on Windows, Geeza Pro on the Mac); Vazirmatn, one of the bundled fonts, has Arabic and Persian itself. Since 1.5.7 that goes for signs too (★ ✓ ♥). Emoji are plain shapes in the text's own material on Windows and empty boxes on a Mac: leave them out, unless the person asks for one and works on Windows. Vowel marks sit roughly over their letters. Scripts that need more shaping (Hindi and the other Indic scripts) don't draw correctly; TextizoFX, for flat text, joins them since its 1.5.9. The In and Out rows count letters in reading order, so right-to-left text animates from the right.

**Will it fit?** With the default camera, a 16:9 frame is about 4.6 units wide where the text stands. The text's width is about Size × Tracking × the sum of its letters' widths. A capital takes, at Size 1: Anton or Bebas Neue 0.33, Oswald 0.38, Impact 0.44, Bangers 0.43, Kanit 0.45, Poppins 0.51, Barlow 0.52, Arial Black 0.56, Roboto 0.57, Inter 0.59, Luckiest Guy 0.61, Montserrat or Rubik 0.63, Archivo Black 0.72 (small letters about 15% less, but as much in Anton, Bebas Neue, Bangers, Luckiest Guy and Impact). The camera looks from the side (`T3CamOrbit` -18), so the nearer end looks bigger: keep the line under about 85% of the width. In short, at Size 1 with the default camera:

| Font | Capitals that fit on a line |
|---|---|
| Anton, Bebas Neue | about 11 |
| Impact, Bangers, Kanit | about 8 |
| Arial Black, Poppins, Inter | about 6 to 7 |
| Montserrat, Archivo Black | about 5 to 6 |

For longer text, lower `Size` (Size 0.6 fits about 1.7 times as many letters), split it into lines, or move the camera back (`T3CamDistance`).

## 4. Animation rows (In and Out pages)

Each page has seven rows. Every row has an ID start, written here as `<row>`:

| Row | In ID start | Out ID start | What moves | Value with the row off |
|---|---|---|---|---|
| Opacity | `T3InOpacity` | `T3OutOpacity` | see-through (0) to solid (1) | 1 |
| Blur | `T3InBlur` | `T3OutBlur` | blur of each piece: 0.1 is soft, 0.2 very soft (0.25 at most) | 0 |
| Position | `T3InPos` | `T3OutPos` | offset X, Y, Z in units | 0, 0, 0 |
| Size | `T3InSize` | `T3OutSize` | size about each piece's centre (1 = normal) | 1 |
| Tracking | `T3InTrack` | `T3OutTrack` | the space each letter takes, added to 1: 0 is normal, 2 three times as wide (the letters spread apart) | 0 |
| Rotation | `T3InRot` | `T3OutRot` | turn about each piece's centre, X, Y, Z in degrees | 0, 0, 0 |
| Explosion | `T3InExplode` | `T3OutExplode` | distance each piece flies, each in its own random direction | 0 |

A row's inputs (add the ending to its ID start, for example `T3InBlur` + `On` = `T3InBlurOn`):

| Ending | Meaning |
|---|---|
| `On` | 1 turns the row on. A row that is off does nothing, whatever its other values. |
| `Pieces` | what moves: 0 letters, 1 words, 2 lines (a word or a line scales and turns as one piece about its middle: Size, Rotation, Explosion's spin, the Overlap rows) |
| `Order` | 0 left to right, 1 right to left, 2 centre out, 3 edges in, 4 random one by one, 5 random |
| `Start`, `End` | the row's first and last frame, counted from the clip's first frame (frame 0) |
| `Stagger` | how the pieces follow each other, in percent (section 5) |
| `From` | In rows only: the start value. Position and Rotation have `FromX`, `FromY`, `FromZ`. |
| `To` | the end value. Position and Rotation have `ToX`, `ToY`, `ToZ`. |
| `Ease` | the motion's curve (section 6) |

An In row moves each piece from its `From` value to its `To` value. An Out row has no `From`: it moves each piece from where the In row left it (or from the value with the row off) to its `To` value. So an In Opacity row 0 → 1 and an Out Opacity row → 0 fade the text in and out.

The Explosion row has more: `Damping` (0 to 8: slows the end of the flight), `Variance` (0 to 1: pieces at different speeds), `SpinX`, `SpinY`, `SpinZ` (degrees each piece turns while flying), `PreRoll` (frames: starts the flight that many frames before `Start`) and `Reverse` (1: the pieces go in reverse order; on the In page they also fly out instead of in).

Common rows:

- **Blur-in reveal:** Blur from 0.1 to 0 with Opacity from 0 to 1, by letters, left to right, Out Cubic and Out Quad. Each letter takes 4 to 8 frames and starts 1 to 2 frames after the one before (section 5): for 8 letters, Stagger 25 and End = Start + 8 + 2 × 7 = Start + 22.
- **Pop:** Size from 0 (or 0.6) to 1, Out Back (or Out Elastic for a wobble), with a quick Opacity row.
- **Flip up:** Rotation `FromX` 90 to 0 with Opacity, Out Cubic.
- **Close in:** Tracking from 1.5 to 0 by letters, centre out, Out Cubic, with Opacity.
- **Assemble:** Explosion from 1.5 to 0 with Opacity, Out Cubic; out: Explosion to 1.5 with Opacity to 0, In Cubic.
- **Exit:** Opacity to 0 with Blur to 0.1, by words, In Cubic, 8 to 12 frames before the clip ends.

**Sync to Speech** (the In page's first section; inputs `T3InSync` and `T3InSyncWords`, Words Shown): with `T3InSync` 1 the words stay hidden until Words Shown reaches their number (1 the first word, 2 the second ...). Each word's In rows then play from the frame it came in, over their own `Start`–`End` window (the earliest row's `Start` lands on that frame, the others keep their distance from it), its letters staggered within the word; the Out rows keep the clip's own timing. Give the In rows a short window for one word (6 to 10 frames, Stagger about 30). Words Shown needs a key on the frame each word is said; with no keys at all every word stays hidden. When you know the frames (the word's second x the frame rate, counted from the clip's first frame), write the keys as a second node beside the first, and connect it:

```
				T3InSync = Input { Value = 1, },
				T3InSyncWords = Input { SourceOp = "Textizo3D1Words", Source = "Value", },
```

```
		Textizo3D1Words = BezierSpline {
			KeyFrames = {
				[0] = { 0, Flags = { Linear = true, }, },
				[12] = { 1, Flags = { Linear = true, }, },
				[21] = { 2, Flags = { Linear = true, }, },
			},
		},
```

`[0]` holds 0 (or 1, when the first word is said on frame 0), then comes one key per word: its frame in the brackets, its number after them. Section 20 has a whole file. When you don't know the frames, leave `T3InSyncWords` out and tell the user to key Words Shown in the Inspector, a key on the frame each word is said.

**On its own frame a word looks as its In rows start it.** An Opacity row starts from 0: the word is still invisible there and readable a few frames later. That suits speech and is late for a beat. For words that must hit a beat, leave the Opacity row out and let Size, Position or Blur bring them in. Size goes by words (`Pieces` 1), from about 1.2, or 1.5 for a word that stands alone: by letters, the letters would cross each other. Keep `ofxMotionBlur` 0 in a node with timed words: it mixes in the moment before the key, so each word would be half transparent on its own frame.

**Overlap rows** (1.1; the In page's last four sections, Overlap 1 to 4, IDs `T3Ov1` to `T3Ov4`): each plays one property at frames of its own, on top of the In and Out rows: a pop that settles, a bounce after the text lands, a spin while it slides in. A row's inputs (`T3Ov1` + the ending):

| Ending | Meaning |
|---|---|
| `On` | 1 plays the row |
| `Prop` | what it animates: 0 Size, 1 Position, 2 Rotation, 3 Opacity, 4 Blur, 5 Tracking |
| `Pieces`, `Order`, `Start`, `End`, `Offset`, `Stagger`, `Ease`, `EaseCurve` | as an In row's (section 5); its own frames from the clip's frame 0 (default 0 to 30) |
| `SizeFrom`, `SizeTo` | Size: multiplies the size the rows above give (1 leaves it, 1.2 is 20% bigger) |
| `PosFromX`, `PosFromY`, `PosFromZ`, `PosToX`, `PosToY`, `PosToZ` | Position: added to the rows' offsets, in units |
| `RotFromX`, `RotFromY`, `RotFromZ`, `RotToX`, `RotToY`, `RotToZ` | Rotation: added to the rows' turns, in degrees |
| `OpacityFrom`, `OpacityTo` | Opacity: multiplies the rows' opacity (1 leaves it) |
| `BlurFrom`, `BlurTo` | Blur: added to the rows' blur (0 leaves it; 0.1 soft) |
| `TrackFrom`, `TrackTo` | Tracking: added to the rows' tracking (0 leaves it) |

In the viewer each row that is on shows as a lane under the timeline strip (its Start and End frames, dragged to retime it; the strip's `...` menu adds and removes rows), and the In page shows only those rows' sections and the next. Only the values of the row's `Prop` play; write the ones it uses. A row holds its Start values before its `Start` frame and its End values after its `End` frame, as AnimizoFX's Overlap layers do, so its Start values show from the clip's first frame: start Size and Opacity rows at 1 and the others at 0 unless the text should begin changed. Overlap rows keep the clip's own timing (with Sync to Speech too); only the In page's Animation Offset moves them (section 5). Two rows of the same property stack: Size and Opacity multiply, the rest add. Ideas:

- **Pop and settle:** the In Size row 0 to 1.15 with Out Back over frames 0 to 12, and Overlap 1 Size 1 to 0.87 (`Ease` 6) over frames 12 to 20.
- **Bounce after landing:** Overlap 1 Position `PosFromY` 0, `PosToY` 0.15 over frames 30 to 36 (Out Quad), and Overlap 2 Position `PosFromY` 0, `PosToY` -0.15 over frames 36 to 44 (Out Bounce): up and back down.
- **Spin while it slides in:** the In Position row, and Overlap 1 Rotation `RotFromY` -180, `RotToY` 0 by letters over the same frames.
- **Pulse for a beat:** Overlap 1 Size 1 to 1.12 over frames 48 to 52 (Out Quad), and Overlap 2 Size 1 to 0.893 over frames 52 to 58 (In Out Cubic).

## 5. Timing

Frames count from the clip's first frame (0). A 5-second clip at 24 fps has frames 0 to 119; at 30 fps, 0 to 149. Work out frames from the clip's length and frame rate; when you don't know them, use 24 fps and 120 frames and say so.

How a row spreads over its pieces (N letters, words or lines; spaces and line breaks don't count):

- `End - Start` is the whole row: the first piece starts at `Start`, the last ends at `End`.
- With `Stagger` 0 all pieces move together. With `Stagger` 100 each starts when the one before ends. In between they overlap.
- Each piece moves for **S = (End - Start) / (1 + k × R)** frames, where k = Stagger / 100 and R = N - 1 (for centre out and edges in, R = the whole part of (N - 1) / 2). Piece number r (0, 1, 2, …) starts at **Start + r × k × S**.
- **To give each piece `span` frames and a `gap` between their starts:** Stagger = 100 × gap / span and End = Start + span + gap × R. For "HELLO" (5 letters, R = 4), span 8 and gap 2: Stagger 25, End = Start + 16.

**Animation Offset** (1.1; `T3InOffset`, the In page's first control, and `T3OutOffset`, the Out page's; whole frames, default 0) moves a page's whole animation later by that many frames (below 0: earlier) without changing any row's own frames: `T3InOffset` moves the In rows, the Overlap rows and Sync to Speech's words, `T3OutOffset` the Out rows. Write the rows' frames as usual and leave both at 0, unless the user asks to shift a whole entrance or exit (`T3InOffset` 12 starts everything half a second later at 24 fps). Once moved, every row must still end before the clip's last frame. Every row also has its own Animation Offset (1.1; the row's ID + `Offset`, after its End Frame: `T3InSizeOffset`, `T3OutOpacityOffset`, `T3Ov1Offset` ...; whole frames, default 0): it moves that row alone, on top of its page's (a row with `Start` 0, `End` 20 and `Offset` 10 plays from frame 10 to 30). Use it to start one property a little after the others without rewriting its frames; leave it at 0 otherwise.

The text holds still between the In rows' last frame and the Out rows' first frame. Textizo3D reuses that still frame instead of drawing it again (`T3HoldStill`, on by default).

## 6. Eases

`Ease` takes a number: 0 Linear; 1 In Quad, 2 Out Quad, 3 In Out Quad; 4 In Cubic, 5 Out Cubic, 6 In Out Cubic; 7 In Quart, 8 Out Quart, 9 In Out Quart; 10 In Quint, 11 Out Quint, 12 In Out Quint; 13 In Sine, 14 Out Sine, 15 In Out Sine; 16 In Expo, 17 Out Expo, 18 In Out Expo; 19 In Circ, 20 Out Circ, 21 In Out Circ; 22 In Back, 23 Out Back, 24 In Out Back; 25 In Elastic, 26 Out Elastic, 27 In Out Elastic; 28 In Bounce, 29 Out Bounce, 30 In Out Bounce; 31 Custom.

**Custom (31) is the row's own curve.** It lives in the row's hidden input `<Ease>Curve` (`T3InPosEaseCurve` for the In Position row, and so on) as four numbers `x1 y1 x2 y2`: CSS's `cubic-bezier(x1, y1, x2, y2)`, time across with x1 and x2 from 0 to 1, the way up with y1 and y2 free to go below 0 or above 1 (anticipation, overshoot). In Resolve, the **Custom** button right under each row's Ease opens a window where the user drags the curve's two handles. In a kit spec, write the row's `"ease": "cubic-bezier(0.1, 1, 0.35, 1)"`: the tool sets Ease to Custom and the curve; `to-spec` writes such a row back the same way.

Out eases (2, 5, 8, 17) suit entrances: fast, then settling. In eases (1, 4) suit exits. Out Back (23) overshoots a little: good for pops. Out Elastic (26) and Out Bounce (29) wobble: sticker style.

### Viewer keyframes (`ViewerKeys`)

The viewer's keyframes move the whole text (not piece by piece, as the rows do). `ViewerKeys` holds them as text, a key a line, the lines joined with `\n`:

```
frame|PositionX|PositionY|PositionZ|Size|RotationX|RotationY|RotationZ|ease
```

- `frame`: counted from the clip's first frame (0). One key a frame; the text holds the first key's transform before it and the last one's after it.
- The seven numbers: the text's transform at that frame, in the units of the inputs of the same names (section 3): Size is a factor of the text's own size, rotations are degrees.
- `ease`: the curve of the way from this key to the next one (the last key's is not used): 0 Linear, 1 to 30 as the rows' eases above, -1 Hold (it stays, then jumps at the next key), or -2 the user's own curve, written as four more numbers on the line: `...|-2|x1|y1|x2|y2`, CSS's `cubic-bezier(x1, y1, x2, y2)` (time across with x1 and x2 from 0 to 1, the way up: y1 and y2 may go below 0 or above 1 to anticipate or overshoot; the viewer's editor shows -0.6 to 1.6). The viewer's picker offers Linear 0, Ease In 4, Ease Out 5, Ease In Out 6, Back 23, Elastic 26, Bounce 29, Hold -1 and Custom -2.
- A last line `base|PositionX|...|RotationZ` (the viewer writes it): the transform inputs' values when the keys took over. With it, those inputs move, size (by their ratio) and turn the whole animation by their distance from it. Leave it out in a node you write: then the inputs leave the keys be.

Example: `0|-3|0|0|1|0|0|0|-2|0.1|1|0.35|1\n18|0|0|0|1|0|0|0|6` slides the text in from the left on a fast-then-gentle curve of its own, then holds it.

With the kit's tool, write keys in the spec as a list (fields left out keep the node's values, so a look's rotation stays):

```json
"keys": [
  {"frame": 0, "position": [-3, 0, 0], "ease": "cubic-bezier(0.1, 1, 0.35, 1)"},
  {"frame": 18, "position": [0, 0, 0], "ease": "out_back"},
  {"frame": 40, "position": [0, 0.3, 0], "size": 1.2, "ease": "hold"}
]
```

`ease` takes the rows' names (`linear`, `in_quad` ... `in_out_bounce`), `hold`, the picker's `ease_in`, `ease_out`, `ease_in_out`, `back`, `elastic`, `bounce`, a code, or `cubic-bezier(x1, y1, x2, y2)`. `python tools/textizo3d_preset.py keys "<file.setting>"` reads a node's keys back as that list, and `to-spec` writes them so. `reference/inputs.json` (`viewer_keys`) says all of this as data.

## 7. Shape (the Text page's Shape section)

- `ExtrusionDepth` (default 0.25): how deep the letters are, in units. 0.3 to 0.4 looks bold; 0.1 is a thin plate.
- `BevelDepth`, `BevelWidth` (default 0.015): the rounded or chamfered edge around the front face. 0.03 catches more light (chrome, gold); 0 is a sharp edge. Thin fonts take small bevels.
- `FrontBevel`, `BackBevel`: which edges get the bevel (1 = yes).
- `SmoothingAngle` (default 30): corners sharper than this stay sharp; corners softer than it are shaded smooth.
- **Export 3D Model...** (a button at the end of the section, 1.0.1 or later; nothing for a preset to set): saves the letters as an OBJ file with its MTL beside it, for Fusion's FBX Mesh 3D, Blender and other 3D apps: the font, size, extrusion and bevels, without the animation, Position or Rotation. In Fusion the model takes FBX Mesh 3D's own material (white until one is connected); leave its Multi Material option off (it crashed Resolve 21.2 in a test).

## 8. Material

- `FaceColor`: the front faces. `SideColor`: the sides and bevels. A darker or more saturated side colour gives depth.
- `LinkColors` (Link Colors, the Color section's first control, on by default): 1 gives the sides the face's colour and `SideColor` is ignored; 0 lets `SideColor` colour the sides. Every ready look sets it to 0. Whenever you give `SideColor` a colour of its own, set `LinkColors` to 0, or the sides stay the face's colour.
- `T3Roughness` (0 mirror to 1 matte, default 0.35) and `T3Metal` (0 plastic to 1 metal): metal takes its colour into its reflections (gold, chrome, copper); plastic reflects white highlights over its colour.
- `T3Coat` (default 0.4) with `T3CoatRough` (0.06): a clear varnish on top that adds a sharp gloss, even on rough or coloured plastic. `T3Specular` (Reflectivity, default 1): the strength of non-metal reflections.
- `T3Emission` (0 to 1): the colour glows by itself, without light. Use it for neon (with the Bloom).
- **Wear:** `T3Bump` (face dents, 0 to 1), `T3Scratches` (fine grooves, 0 to 1), `T3Smudges` (patchy roughness, default 0.15). Details: `T3BumpStyle` (0 hammered dimples, 1 smooth lumps), `T3BumpSize`, `T3BumpDetail`, `T3SideBump`, and the scratches' count, length, width, angle and seed.
- **Bloom and Edge Glow** (2D, over the picture): Bloom, `T3Glow` (0 to 3), lights up everything brighter than `T3GlowThreshold` (Bloom Threshold, 0 to 1), spread by `T3GlowSize` (Bloom Size, default 20; sizes are for a 1920-wide frame and scale with it). `T3EdgeGlow` (0 to 3) draws a glowing line along every front face's edge in `EdgeColor`, `T3EdgeWidth` thousandths of the frame's width wide, softened by `T3EdgeSoft`. Glows add light; where there are no letters that light carries its own opacity (its brightest channel), so it shows on Resolve's Edit page and over video.
- **Effects** (the **Effects** page, the fourth tab: a section each, Float, Glow ... Dust; every one off by default and in every look, animated by the clip's time). Directions are angles in degrees: 0 right, 90 up, -90 down, 180 left. Fire, Frost, Smoke and Electric have **Inside the Letters** (`T3FireInside`, `T3FrostInside`, `T3SmokeInside`, `T3ElectricInside`, default 0): 0 the effect spreads round the letters, 1 it stays within their shapes (letters filled with fire, frost, smoke or arcs). Fire, Frost, Smoke, Light Rays, Shine and Dust have **Center Effect** (1.1; `T3FireCenter`, `T3FrostCenter`, `T3SmokeCenter`, `T3RaysCenter`, `T3ShineCenter`, `T3DustCenter`, default 0): 1 makes the effect come only from an area in the middle of the text, which **Center X** (`T3FireCenterX` and so on: % of the text's width along it, 0 its middle, -50 its left end, 50 its right end), **Center Y** (`...CenterY`: % of the text's height, up positive) and **Center Width** (`...CenterWidth`: % of the text's width, 0 a point; default 30, Light Rays 0, Shine 40) move and size; they show in the Inspector only while Center Effect is on. Fire, Frost, Smoke and Dust keep their Direction (flames rising from the middle of the title, mist falling from it); Light Rays burst out all round from the area's point (a sunburst behind the text; Center Width stretches the light along the text, `T3RaysDirection` isn't used); Shine's band sweeps across the area only, along `T3ShineDirection` (a glint in the middle; Center Width 0 a small one).
  - **Float** (`T3FloatOn` 1): the letters drift and sway gently all through the clip, on top of their In and Out rows (letters that come in, then float). The section's controls:
    - `T3FloatPieces` (Float By): 0 letters, 1 words, 2 lines, 3 the whole text. A word, a line or the whole text moves and turns as one piece about its middle.
    - `T3FloatStyle`: 0 Random (each piece keeps its own time), 1 Wave Left to Right, 2 Wave Right to Left, 3 Wave from the Middle, 4 Together (all in step).
    - `T3FloatAmount` (0 to 3, default 1: multiplies the three distances; 0 only turns) and `T3FloatRotation` (0 to 3, default 1: multiplies the three turns; 0 only drifts).
    - `T3FloatSpeed` (default 1: a swing about every 3 seconds; 2 is twice as fast).
  - **Float Details** (the section right under it):
    - `T3FloatX`, `T3FloatY`, `T3FloatZ`: sideways, up and down, towards the camera, in % of a letter's height (defaults 4, 9, 8).
    - `T3FloatRotX`, `T3FloatRotY`, `T3FloatRotZ`: tipping, turning (the sides catch the light), rocking, in degrees (defaults 4.5, 7, 3).
    - `T3FloatWave` (Wave Length): how many pieces one wave spans (default 6).
    - `T3FloatPace` (Pace Variation, Random only): 0 all at one pace (default 1).
    - `T3FloatRipple`: a quicker little wave on top, 0 to 1 (default 0.35; 0 one smooth swing).
    - `T3FloatEaseIn`: the seconds the float takes to grow from still at the clip's start (default 0).
    - `T3FloatSeed`: another random pattern.
    - Distances go by the letters' size and the pace by seconds, so any Size and frame rate float alike.
  - Float ideas: dreamy or "alive" titles at the defaults; a bobbing wave (`T3FloatStyle` 1, `T3FloatY` 15, `T3FloatRotation` 0); a hanging sign that sways (`T3FloatPieces` 3, `T3FloatRotZ` 6); words bobbing on water (`T3FloatPieces` 1, `T3FloatRotX` 10); Amount 2 to 3 for a wild float.
  - **Glow** (`T3GlowFxOn` 1): a soft glow round the whole text, behind it. `T3GlowFxAmount` (0 to 3, default 1), `T3GlowFxSize` (0 to 4, default 1: about 30 pixels), `T3GlowFxTextColors` (1, default: the letters' own colours; 0: `GlowFxColor`, default 1, 0.82, 0.35). The plugin is a generator, so Resolve's own Glow can't be put on it on the Edit page: this is the text's glow.
  - **Fire** (`T3FireOn` 1): flames off the letters, drawn behind them, and embers flying. `T3FireFlames` (0 to 2, default 1; 0 leaves only embers), `T3FireHeight` (0 to 3, default 1: about a fifth of the frame's height), `T3FireEmbers` (0 to 3, default 1, how many sparks), `T3FireSpeed` (default 1), `T3FireDirection` (default 90, up), `FireColor` (the flames' main colour, default orange 1, 0.42, 0.06; their cores are hotter, their tips deeper). Made for the lava look (Textizo3D-03A); embers alone (`T3FireFlames` 0) suit the fight-night looks.
  - **Frost** (`T3FrostOn` 1): cold mist off the letters and snowflakes drifting. `T3FrostMist` (0 to 2, 0 leaves only snow), `T3FrostHeight` (how far mist and snow go), `T3FrostSnow` (0 to 3, how many flakes), `T3FrostSpeed`, `T3FrostDirection` (default -90, down), `FrostColor` (default 0.75, 0.92, 1). Made for the ice look (Textizo3D-02A); also cold chrome.
  - **Smoke** (`T3SmokeOn` 1): smoke drifting off the letters; unlike the light effects it covers what is behind it. `T3SmokeAmount` (0 to 2), `T3SmokeHeight` (0 to 3, default 1: about a third of the frame's height), `T3SmokeSpeed`, `T3SmokeDirection` (default 90, up), `SmokeColor` (default dark grey 0.32, 0.32, 0.35; white 0.9, 0.9, 0.9 for steam).
  - **Electric** (`T3ElectricOn` 1): crackling arcs round the letters. `T3ElectricAmount` (0 to 3), `T3ElectricReach` (0 to 3, how far the arcs jump), `T3ElectricSpeed` (how fast they flicker), `ElectricColor` (default 0.45, 0.75, 1).
  - **Light Rays** (`T3RaysOn` 1): rays streaming out from behind the letters, as if lit from behind. `T3RaysAmount` (0 to 3), `T3RaysLength` (0 to 3), `T3RaysDirection` (default 90, up), `RaysColor` (default warm white 1, 0.92, 0.75).
  - **Shine** (`T3ShineOn` 1): a band of light sweeping across the letters, again and again. `T3ShineAmount` (0 to 3), `T3ShineWidth` (0 to 3), `T3ShineEvery` (seconds from one sweep to the next, default 2.5; the first starts at the clip's start), `T3ShineDirection` (the way the band travels, default -20), `ShineColor`. For gold, chrome and logos.
  - **Sparkles** (`T3SparkleOn` 1): four-point star glints twinkling on the letters. `T3SparkleAmount` (0 to 3), `T3SparkleSize` (0 to 3), `T3SparkleSpeed` (twinkle speed), `SparkleColor` (warm 1, 0.88, 0.55 on gold; icy 0.8, 0.95, 1 on ice). For gold, chrome, diamond, pearl and money.
  - **Glitch** (`T3GlitchOn` 1): now and then slices of the picture jump and its colours split. `T3GlitchAmount` (0 to 3, how far), `T3GlitchFrequency` (0 to 3, how often), `T3GlitchDirection` (the way the slices jump, default 0: sideways).
  - **Dust** (`T3DustOn` 1): fine dust drifting slowly through the whole frame, a few motes near the camera big and out of focus; light added over the picture. `T3DustAmount` (0 to 3), `T3DustSize` (0 to 3), `T3DustSpeed`, `T3DustDirection` (default 60: up and to the right), `DustColor` (default warm white 1, 0.93, 0.82). For trailer-style, serious titles.
  - Effects make every frame move, so they are drawn frame by frame (Reuse Still Frames can't hold them). A 1080p frame takes a few milliseconds more; all ten light effects together about 11 ms. Float costs next to nothing.

## 9. Camera

- `T3CamDistance` (default 4.8) and `T3CamFov` (field of view, default 30): a closer camera with a wider field (3.2 and 45) exaggerates the perspective for a heroic look.
- `T3CamOrbit` (default -18): the camera turned around the text, in degrees. 0 looks straight on.
- `T3CamTilt` (default 10): above (positive) or below (negative) the text. -12 to -16 looks up at it, which makes it feel big.
- `T3CamTargetY`: the height the camera looks at.
- `T3CamDrift` (degrees) and `T3CamPush` (percent): a slow orbit and push-in over the whole clip. They make every frame different, so the still frames are drawn every time.
- **A camera move of your own** (a turn, a push-in on a word): keys on `T3CamOrbit`, `T3CamTilt`, `T3CamDistance` or `T3CamTargetY`, written as a second node like the words' keys (section 4), for example `T3CamOrbit = Input { SourceOp = "CameraOrbit", Source = "Value", },`. For a move that starts and ends softly give the keys handles, a third of the way to the other key: `CameraOrbit = BezierSpline { KeyFrames = { [0] = { -30, RH = { 40, -30 }, }, [119] = { 25, LH = { 79, 25 }, }, }, },`. Several Textizo3D nodes that name the same spline share the camera (section 20).
- **Render Quality:** `ofxMotionBlur` (1 smooths fast moves; `BlurQuality`, default 4; `ofxShutterAngle`, default 180: the blur is as long as half a frame's move), `EdgeSmoothing` (1 off, 2 four samples (default), 3 to 8 eight samples), `T3HoldStill` (keep it 1).
- **How much Blur Quality:** the blur is made of that many copies of the text, and a fast word shows them when they lie too far apart. Give it about 20 for each unit the word moves in one frame, whether the word moves or the camera; more in vertical video and for words nearer to the camera than the default 4.8. The default 4 is enough for slow moves, words that fly past the camera need 40 to 64 (64 is the most). Every copy is drawn: a word with 40 takes about twice as long to draw as one without blur.

## 10. Light, shadows and reflections

- **Key light:** `T3KeyIntensity` (default 0.9), `KeyColor`, `T3KeyAngle` (around, default -35), `T3KeyHeight` (up, default 40), `T3KeySpread` (cone, default 70), `T3KeyFalloff` (its edge's softness). It casts the shadows.
- **Shadows:** `T3Shadows` (1 on), `T3FloorMode` and `T3WallMode` (0 off, 1 Shadow Only, 2 Visible), `T3ShadowDarkness` (default 0.6), `T3ShadowSoftness` (default 0.015). Shadow Only is an invisible floor or wall that shows only the shadow: it grounds the text over footage. Visible draws the plane in `FloorColor` or `WallColor`. `T3FloorGap` and `T3WallDistance` place them.
- **Fill and ambient:** `T3FillIntensity` (default 0.25) with `FillColor` and `T3FillAngle`; `T3AmbientIntensity` (default 0.2); `T3UnderIntensity` (0) with `UnderColor`, a light from below (good with a camera looking up).
- **Reflections:** `T3EnvIntensity` (default 1) sets how much of the environment the letters reflect. The environment is a vertical gradient from `EnvironmentBottom` to `EnvironmentTop` with bright vertical light strips (`T3Strips` brightness, `T3StripCount`, `T3StripWidth`), turned by `T3EnvRotation`. This gradient shows only in reflections; it doesn't light the letters. An Environment Image or Shader (section 11) also lights them softly. Metal looks best with bright strips over a dark bottom.

## 11. Textures and shaders

- `FaceTexture`, `SideTexture`: an image multiplied into the face or side colour. With a white colour the image shows as it is; where the image is transparent, the plain colour shows. PNG, JPG, TGA, BMP, PSD, GIF and HDR work.
- `TexMapping`: 0 the image spans the whole text, 1 each word, 2 each letter. `TexScale` (default 1): repeats across that area (2 = twice). Side textures run along each letter's outline (one repeat per capital's height) and across the depth.
- `EnvImage`: a 2:1 panorama (equirectangular, HDR or JPG/PNG) the letters reflect and are lit by, in place of the gradient and strips. `T3EnvRotation` turns it.

**Textures Textizo3D carries.** Write them as `textures/<file>`: Textizo3D finds them inside its own installation, on every computer.

<!-- textures -->
- `textures/camo.jpg`
- `textures/carbon-fiber.jpg`
- `textures/diamond-glitter.jpg`
- `textures/distressed-white.jpg`
- `textures/env-arena.hdr`
- `textures/env-sky.hdr`
- `textures/env-studio.hdr`
- `textures/env-sunset.hdr`
- `textures/gold-brushed.jpg`
- `textures/gold-glitter.jpg`
- `textures/gold-gradient.jpg`
- `textures/ice-caustics.jpg`
- `textures/ice.jpg`
- `textures/lava-molten.jpg`
- `textures/lava.jpg`
- `textures/leopard.jpg`
- `textures/money-grain.jpg`
- `textures/money-streaks.jpg`
- `textures/paisley.jpg`
- `textures/silver-brushed.jpg`
<!-- /textures -->

**The user's own images** are full paths with forward slashes, for example `"C:/Users/me/Pictures/marble.jpg"` (Windows) or `"/Users/me/Pictures/marble.jpg"` (Mac). The file must exist at that path on the computer that renders. Ask the user for the path; never invent one.

**Shaders.** `FaceShader`, `SideShader` and `EnvShader` take a Shadertoy-style GLSL file (GLSL 3.30, `texture()` not `texture2D()`) with this function:

```glsl
void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = fragCoord / iResolution.xy;
    float s = 0.5 + 0.5 * sin(6.2831853 * (uv.x * 3.0 + uv.y * 1.5 - iTime * 0.5));
    vec3 a = vec3(1.0, 0.25, 0.55);
    vec3 b = vec3(0.2, 0.6, 1.0);
    fragColor = vec4(mix(a, b, smoothstep(0.35, 0.65, s)), 1.0);
}
```

- It gets `iResolution` (1024 × 1024 for the face and side shaders, 512 × 256 for the environment), `iTime` (seconds from the clip's first frame × `ShaderSpeed`), `iTimeDelta`, `iFrame`, `iFrameRate`, `iDate`, `iMouse` (always 0), `iChannel0` (the matching image: Face Texture, Side Texture or Environment Image; black without one), `iChannel1` (a 256 × 256 noise texture), `iChannel2` and `iChannel3` (black) and `iChannelResolution`.
- A face or side shader's picture is used like a texture: it multiplies the colour (keep `FaceColor` white and `T3Metal` 0 to see its colours; `T3Emission` 0.3 to 0.6 makes it glow).
- The environment shader draws the panorama: x once around, y from straight down (0) to straight up (1).
- Give the user the shader as its own code block marked `glsl`, ask them to save it as a `.glsl` file (for example in Documents), and point the node to it with a full path. **Shader Status** on the Textures page shows whether it compiled.
- A slow shader slows every frame; one that takes seconds per frame can make the graphics driver reset. Keep loops short.

## 12. What looks good

**House style:**

- **Still by default.** Textizo3D starts with every row off; add animation only when asked.
- **Fast entrances, a still hold, quick exits.** Reveals take 8 to 20 frames: blur-ins (Blur and Opacity by letters) or sticker-style pops (Size with Out Back or Out Elastic, a little Rotation Z). The text then holds still. No long slides across the frame.
- **Short, big text:** one to four words, filling about half to three quarters of the frame's width.
- **Weight:** heavy fonts (Anton, Archivo Black, Luckiest Guy, Montserrat Black, Poppins Black, Impact) read best in 3D. Give them depth (`ExtrusionDepth` 0.3 to 0.4) and a small bevel (0.02 to 0.04).
- **Camera:** the default three-quarter view, or a low hero angle (`T3CamTilt` -12 to -16, `T3CamFov` 40 to 45, `T3CamDistance` 3 to 3.5).
- **Over footage:** a Shadow Only floor or wall, and Edge Glow or a darker side colour to separate the text from the picture.
- **Moving letters:** `ofxMotionBlur` 1 with enough `BlurQuality` for their speed (section 9), but not with words timed to speech or music (section 4).

**Material recipes** (checked in Textizo3D's renders; values not listed stay at their defaults):

| Look | Values |
|---|---|
| Chrome | `FaceColor` 0.95, 0.95, 0.97; `SideColor` 0.75, 0.77, 0.8; `T3Metal` 1; `T3Roughness` 0.05; `T3Coat` 0; `T3Smudges` 0; `T3EnvIntensity` 1.6; `T3Strips` 1; `T3StripCount` 12; `T3StripWidth` 1.4; `EnvironmentTop` 1, 1, 1; `EnvironmentBottom` 0.01, 0.01, 0.015; `T3KeyIntensity` 0.6; `ExtrusionDepth` 0.3; bevels 0.03 |
| Gold | `FaceColor` 1, 0.86, 0.5; `SideColor` 0.9, 0.62, 0.2; `T3Metal` 1; `T3Roughness` 0.15; `T3Coat` 0; `T3Smudges` 0.1; `T3EnvIntensity` 1.6; `T3Strips` 1; `T3StripCount` 14; `EnvironmentTop` 1, 0.95, 0.85; `EnvironmentBottom` 0.15, 0.1, 0.04; `T3KeyIntensity` 0.8; bevels 0.03 |
| Glossy plastic (candy) | `FaceColor` 1, 0.22, 0.5; `SideColor` 0.75, 0.06, 0.3; `T3Roughness` 0.35; `T3Coat` 1; `T3CoatRough` 0.04; `T3Smudges` 0; `ExtrusionDepth` 0.35; bevels 0.04 |
| Bold red plastic | `FaceColor` 0.95, 0.08, 0.1; `SideColor` 0.55, 0.02, 0.04; `T3Roughness` 0.3; `T3Coat` 1; `T3CoatRough` 0.03; `T3Smudges` 0; `ExtrusionDepth` 0.4; `BevelDepth` 0.035; `BevelWidth` 0.03; `T3FloorMode` 1 |
| Neon | `FaceColor` 0.25, 0.95, 1; `SideColor` 0.04, 0.18, 0.25; `T3Emission` 0.9; `T3Glow` 1.2; `T3GlowSize` 50; `T3GlowThreshold` 0.35; `T3EdgeGlow` 1.2; `EdgeColor` 0.85, 1, 1; `T3KeyIntensity` 0.25; `T3FillIntensity` 0.1; `T3AmbientIntensity` 0; `T3EnvIntensity` 0.3; `T3Strips` 0.2; `T3Smudges` 0 |
| Matte | `FaceColor` 0.95, 0.93, 0.88; `SideColor` 0.55, 0.5, 0.45; `T3Roughness` 0.9; `T3Coat` 0; `T3Smudges` 0; `T3EnvIntensity` 0.3; `T3Strips` 0; `T3FloorMode` 1; `T3ShadowDarkness` 0.5 |
| Worn steel | `FaceColor` 0.7, 0.72, 0.75; `SideColor` 0.45, 0.47, 0.5; `T3Metal` 1; `T3Roughness` 0.35; `T3Bump` 0.6; `T3Scratches` 1; `T3Smudges` 0.4; `T3EnvIntensity` 1.2; `T3Strips` 0.8 |
| Textured | `FaceTexture` a texture (section 11) with `FaceColor` 1, 1, 1; `TexMapping` 0; `T3Roughness` and `T3Metal` to suit the image (metal textures: `T3Metal` 1) |

## 13. Ready looks

Textizo3D's **Look** menu has these looks. On the Edit page, or on a node already in Fusion, the user can pick them from that menu (it keeps the text). In this guide's numbering, start new looks after them.

<!-- looks -->
| Look | Look menu | What it is |
|---|---|---|
| Textizo3D-01A | 1 | Sapphire: deep royal-blue glitter letters, navy sides, sharp highlights from a studio light; blurs in. |
| Textizo3D-02A | 2 | Ice: chunky letters of clear cyan ice, white caustics inside, a thick rounded bevel, cool bloom. |
| Textizo3D-03A | 3 | Lava: chunky lumpy letters of marbled molten lava, self-lit, a yellow edge glow, a deep rounded bevel. |
| Textizo3D-04A | 4 | Sky chrome: white chrome faces, the sky's blue in the chamfer and the sides, deep extrusion, low camera. |
| Textizo3D-05A | 5 | Gold: bright yellow-gold faces, darker brown-gold sides, a hard chamfer catching the light, low camera. |
| Textizo3D-06A | 6 | Carbon: woven carbon-fibre faces under a glossy clear coat, near-black sides, a thin red edge glow; blurs in. |
| Textizo3D-07A | 7 | Bubblegum: glossy hot-pink plastic, deep magenta sides, a soft pink bloom, rounded letters that pop in. |
| Textizo3D-08A | 8 | Camo: woodland camouflage printed on each letter, dark olive sides, matte, a warm key light; slams in. |
| Textizo3D-09A | 9 | Money, red: glossy red faces with a crisp white stroke, a red-brown extrusion. |
| Textizo3D-10A | 10 | Neon violet: rounded purple letters that glow, deep violet sides, a pink-violet edge glow and a purple bloom; blurs in. |
| Textizo3D-11A | 11 | Pearl puff: inflated italic letters, pearly white-blue faces, blue rims, white specular streaks. |
| Textizo3D-12A | 12 | Bandana: black paisley print on each letter, black sides, a fiery rim and fire light from below. |
| Textizo3D-13A | 13 | Leopard: leopard print on the faces, dark brown sides, fire light from below. |
| Textizo3D-14A | 14 | Fight poster: worn white print, a shallow dark-red extrusion, a red glow from below, a soft shadow behind. |
| Textizo3D-15A | 15 | Arena chrome: silver letters lit by a ring's red and blue lights, a red edge glow. |
| Textizo3D-16A | 16 | Money glow: bright green faces with fine light flecks, a deep extrusion with streaks seen from below, a thin light-green edge glow and a green bloom; high in the frame. |
<!-- /looks -->

- **A look brings its own In and Out rows.** They play until you write their `...On` as 0. Check them first when you add Sync to Speech: a look that fades in letter by letter hides each word on its own frame (section 4).
- **Chrome mirrors what is opposite it.** The white faces of 04A go dark when the camera looks down on them (`T3CamTilt` over about 5) or the text stands low in the frame (`PositionY` under about -0.5 with `T3CamTilt` 0). A `T3CamTilt` of -5 to -10 keeps them bright.

## 14. Control reference

Every input a node can set, with its default. Dropdowns list their numbers. Inputs not listed here are internal: leave them out.

<!-- controls -->
**Text page**

| ID | Control | Kind | Default | Range or choices |
|---|---|---|---|---|
| `Text` | Text | text | "TEXTIZO" | text |
| `Font` | Font Name | string | "Arial Black" | text |
| `Style` | Style Name | string | "Regular" | text |
| `TextCase` | Case | choice | 0 | 0 As Typed, 1 All Caps, 2 Lowercase, 3 Small Caps, 4 All Small Caps |
| `Size` | Size | number | 1 | slider 0 to 5; at least 0 |
| `Tracking` | Tracking | number | 1 | slider 0 to 3; at least 0 |
| `LineSpacing` | Line Spacing | number | 1 | slider 0 to 3; at least 0 |
| `Alignment` | Alignment | choice | 1 | 0 Left, 1 Center, 2 Right |
| `FitToFrame` | Fit to Frame | checkbox | 1 | 0 or 1 |
| `PositionX` | Position and Rotation: Position X | number | 0 | slider -2 to 2 |
| `PositionY` | Position and Rotation: Position Y | number | 0 | slider -2 to 2 |
| `PositionZ` | Position and Rotation: Position Z | number | 0 | slider -2 to 2 |
| `RotationX` | Position and Rotation: Rotation X | number | 0 | slider -180 to 180 |
| `RotationY` | Position and Rotation: Rotation Y | number | 0 | slider -180 to 180 |
| `RotationZ` | Position and Rotation: Rotation Z | number | 0 | slider -180 to 180 |
| `ExtrusionDepth` | Shape: Extrusion Depth | number | 0.25 | slider 0 to 1; at least 0 |
| `BevelDepth` | Shape: Bevel Depth | number | 0.015 | slider 0 to 0.1; at least 0 |
| `BevelWidth` | Shape: Bevel Width | number | 0.015 | slider 0 to 0.1; at least 0 |
| `FrontBevel` | Shape: Front Bevel | checkbox | 1 | 0 or 1 |
| `BackBevel` | Shape: Back Bevel | checkbox | 1 | 0 or 1 |
| `SmoothingAngle` | Shape: Smoothing Angle | number | 30 | slider 0 to 90; allowed 0 to 180 |
| `ViewerKeys` | Viewer Keyframes | string | "" | text |

**In page**

| ID | Control | Kind | Default | Range or choices |
|---|---|---|---|---|
| `T3InOffset` | Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3InSync` | Sync to Speech: On | checkbox | 0 | 0 or 1 |
| `T3InSyncWords` | Sync to Speech: Words Shown | number | 0 | slider 0 to 20; at least 0 |
| `T3InOpacityOn` | Opacity: On | checkbox | 0 | 0 or 1 |
| `T3InOpacityPieces` | Opacity: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3InOpacityOrder` | Opacity: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3InOpacityStart` | Opacity: Start Frame | integer | 0 | slider 0 to 250; at least 0 |
| `T3InOpacityEnd` | Opacity: End Frame | integer | 30 | slider 0 to 250; at least 0 |
| `T3InOpacityOffset` | Opacity: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3InOpacityStagger` | Opacity: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3InOpacityFrom` | Opacity: Start Value | number | 0 | slider 0 to 1 |
| `T3InOpacityTo` | Opacity: End Value | number | 1 | slider 0 to 1 |
| `T3InOpacityEase` | Opacity: Ease | choice | 2 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3InOpacityEaseCurve` | Opacity: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3InBlurOn` | Blur: On | checkbox | 0 | 0 or 1 |
| `T3InBlurPieces` | Blur: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3InBlurOrder` | Blur: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3InBlurStart` | Blur: Start Frame | integer | 0 | slider 0 to 250; at least 0 |
| `T3InBlurEnd` | Blur: End Frame | integer | 30 | slider 0 to 250; at least 0 |
| `T3InBlurOffset` | Blur: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3InBlurStagger` | Blur: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3InBlurFrom` | Blur: Start Value | number | 0.1 | slider 0 to 0.2 |
| `T3InBlurTo` | Blur: End Value | number | 0 | slider 0 to 0.2 |
| `T3InBlurEase` | Blur: Ease | choice | 5 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3InBlurEaseCurve` | Blur: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3InPosOn` | Position: On | checkbox | 0 | 0 or 1 |
| `T3InPosPieces` | Position: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3InPosOrder` | Position: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3InPosStart` | Position: Start Frame | integer | 0 | slider 0 to 250; at least 0 |
| `T3InPosEnd` | Position: End Frame | integer | 30 | slider 0 to 250; at least 0 |
| `T3InPosOffset` | Position: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3InPosStagger` | Position: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3InPosFromX` | Position: Start X | number | 0 | slider -2 to 2 |
| `T3InPosFromY` | Position: Start Y | number | -0.6 | slider -2 to 2 |
| `T3InPosFromZ` | Position: Start Z | number | 0 | slider -2 to 2 |
| `T3InPosToX` | Position: End X | number | 0 | slider -2 to 2 |
| `T3InPosToY` | Position: End Y | number | 0 | slider -2 to 2 |
| `T3InPosToZ` | Position: End Z | number | 0 | slider -2 to 2 |
| `T3InPosEase` | Position: Ease | choice | 5 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3InPosEaseCurve` | Position: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3InSizeOn` | Size: On | checkbox | 0 | 0 or 1 |
| `T3InSizePieces` | Size: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3InSizeOrder` | Size: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3InSizeStart` | Size: Start Frame | integer | 0 | slider 0 to 250; at least 0 |
| `T3InSizeEnd` | Size: End Frame | integer | 30 | slider 0 to 250; at least 0 |
| `T3InSizeOffset` | Size: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3InSizeStagger` | Size: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3InSizeFrom` | Size: Start Value | number | 0 | slider 0 to 4 |
| `T3InSizeTo` | Size: End Value | number | 1 | slider 0 to 4 |
| `T3InSizeEase` | Size: Ease | choice | 23 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3InSizeEaseCurve` | Size: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3InTrackOn` | Tracking: On | checkbox | 0 | 0 or 1 |
| `T3InTrackPieces` | Tracking: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3InTrackOrder` | Tracking: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3InTrackStart` | Tracking: Start Frame | integer | 0 | slider 0 to 250; at least 0 |
| `T3InTrackEnd` | Tracking: End Frame | integer | 30 | slider 0 to 250; at least 0 |
| `T3InTrackOffset` | Tracking: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3InTrackStagger` | Tracking: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3InTrackFrom` | Tracking: Start Value | number | 2 | slider -1 to 3 |
| `T3InTrackTo` | Tracking: End Value | number | 0 | slider -1 to 3 |
| `T3InTrackEase` | Tracking: Ease | choice | 5 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3InTrackEaseCurve` | Tracking: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3InRotOn` | Rotation: On | checkbox | 0 | 0 or 1 |
| `T3InRotPieces` | Rotation: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3InRotOrder` | Rotation: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3InRotStart` | Rotation: Start Frame | integer | 0 | slider 0 to 250; at least 0 |
| `T3InRotEnd` | Rotation: End Frame | integer | 30 | slider 0 to 250; at least 0 |
| `T3InRotOffset` | Rotation: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3InRotStagger` | Rotation: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3InRotFromX` | Rotation: Start X | number | 90 | slider -360 to 360 |
| `T3InRotFromY` | Rotation: Start Y | number | 0 | slider -360 to 360 |
| `T3InRotFromZ` | Rotation: Start Z | number | 0 | slider -360 to 360 |
| `T3InRotToX` | Rotation: End X | number | 0 | slider -360 to 360 |
| `T3InRotToY` | Rotation: End Y | number | 0 | slider -360 to 360 |
| `T3InRotToZ` | Rotation: End Z | number | 0 | slider -360 to 360 |
| `T3InRotEase` | Rotation: Ease | choice | 23 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3InRotEaseCurve` | Rotation: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3InExplodeOn` | Explosion: On | checkbox | 0 | 0 or 1 |
| `T3InExplodePieces` | Explosion: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3InExplodeOrder` | Explosion: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3InExplodeStart` | Explosion: Start Frame | integer | 0 | slider 0 to 250; at least 0 |
| `T3InExplodeEnd` | Explosion: End Frame | integer | 30 | slider 0 to 250; at least 0 |
| `T3InExplodeOffset` | Explosion: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3InExplodeStagger` | Explosion: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3InExplodeFrom` | Explosion: Start Value | number | 1.5 | slider 0 to 3 |
| `T3InExplodeTo` | Explosion: End Value | number | 0 | slider 0 to 3 |
| `T3InExplodeDamping` | Explosion: Damping | number | 0 | slider 0 to 8; at least 0 |
| `T3InExplodeVariance` | Explosion: Variance | number | 0.35 | 0 to 1 |
| `T3InExplodeSpinX` | Explosion: Spin X | number | 180 | slider 0 to 720 |
| `T3InExplodeSpinY` | Explosion: Spin Y | number | 180 | slider 0 to 720 |
| `T3InExplodeSpinZ` | Explosion: Spin Z | number | 240 | slider 0 to 1440 |
| `T3InExplodePreRoll` | Explosion: Pre-Roll | integer | 0 | slider 0 to 250; at least 0 |
| `T3InExplodeReverse` | Explosion: Reverse | checkbox | 0 | 0 or 1 |
| `T3InExplodeEase` | Explosion: Ease | choice | 5 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3InExplodeEaseCurve` | Explosion: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3Ov1On` | Overlap 1: On | checkbox | 0 | 0 or 1 |
| `T3Ov1Prop` | Overlap 1: Property | choice | 0 | 0 Size, 1 Position, 2 Rotation, 3 Opacity, 4 Blur, 5 Tracking |
| `T3Ov1Pieces` | Overlap 1: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3Ov1Order` | Overlap 1: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3Ov1Start` | Overlap 1: Start Frame | integer | 0 | slider 0 to 250; at least 0 |
| `T3Ov1End` | Overlap 1: End Frame | integer | 30 | slider 0 to 250; at least 0 |
| `T3Ov1Offset` | Overlap 1: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3Ov1Stagger` | Overlap 1: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3Ov1SizeFrom` | Overlap 1: Start Size | number | 1 | slider 0 to 4 |
| `T3Ov1SizeTo` | Overlap 1: End Size | number | 1 | slider 0 to 4 |
| `T3Ov1PosFromX` | Overlap 1: Start X | number | 0 | slider -2 to 2 |
| `T3Ov1PosFromY` | Overlap 1: Start Y | number | 0 | slider -2 to 2 |
| `T3Ov1PosFromZ` | Overlap 1: Start Z | number | 0 | slider -2 to 2 |
| `T3Ov1PosToX` | Overlap 1: End X | number | 0 | slider -2 to 2 |
| `T3Ov1PosToY` | Overlap 1: End Y | number | 0 | slider -2 to 2 |
| `T3Ov1PosToZ` | Overlap 1: End Z | number | 0 | slider -2 to 2 |
| `T3Ov1RotFromX` | Overlap 1: Start X | number | 0 | slider -360 to 360 |
| `T3Ov1RotFromY` | Overlap 1: Start Y | number | 0 | slider -360 to 360 |
| `T3Ov1RotFromZ` | Overlap 1: Start Z | number | 0 | slider -360 to 360 |
| `T3Ov1RotToX` | Overlap 1: End X | number | 0 | slider -360 to 360 |
| `T3Ov1RotToY` | Overlap 1: End Y | number | 0 | slider -360 to 360 |
| `T3Ov1RotToZ` | Overlap 1: End Z | number | 0 | slider -360 to 360 |
| `T3Ov1OpacityFrom` | Overlap 1: Start Opacity | number | 1 | slider 0 to 1 |
| `T3Ov1OpacityTo` | Overlap 1: End Opacity | number | 1 | slider 0 to 1 |
| `T3Ov1BlurFrom` | Overlap 1: Start Blur | number | 0 | slider 0 to 0.2 |
| `T3Ov1BlurTo` | Overlap 1: End Blur | number | 0 | slider 0 to 0.2 |
| `T3Ov1TrackFrom` | Overlap 1: Start Tracking | number | 0 | slider -1 to 3 |
| `T3Ov1TrackTo` | Overlap 1: End Tracking | number | 0 | slider -1 to 3 |
| `T3Ov1Ease` | Overlap 1: Ease | choice | 6 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3Ov1EaseCurve` | Overlap 1: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3Ov2On` | Overlap 2: On | checkbox | 0 | 0 or 1 |
| `T3Ov2Prop` | Overlap 2: Property | choice | 0 | 0 Size, 1 Position, 2 Rotation, 3 Opacity, 4 Blur, 5 Tracking |
| `T3Ov2Pieces` | Overlap 2: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3Ov2Order` | Overlap 2: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3Ov2Start` | Overlap 2: Start Frame | integer | 0 | slider 0 to 250; at least 0 |
| `T3Ov2End` | Overlap 2: End Frame | integer | 30 | slider 0 to 250; at least 0 |
| `T3Ov2Offset` | Overlap 2: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3Ov2Stagger` | Overlap 2: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3Ov2SizeFrom` | Overlap 2: Start Size | number | 1 | slider 0 to 4 |
| `T3Ov2SizeTo` | Overlap 2: End Size | number | 1 | slider 0 to 4 |
| `T3Ov2PosFromX` | Overlap 2: Start X | number | 0 | slider -2 to 2 |
| `T3Ov2PosFromY` | Overlap 2: Start Y | number | 0 | slider -2 to 2 |
| `T3Ov2PosFromZ` | Overlap 2: Start Z | number | 0 | slider -2 to 2 |
| `T3Ov2PosToX` | Overlap 2: End X | number | 0 | slider -2 to 2 |
| `T3Ov2PosToY` | Overlap 2: End Y | number | 0 | slider -2 to 2 |
| `T3Ov2PosToZ` | Overlap 2: End Z | number | 0 | slider -2 to 2 |
| `T3Ov2RotFromX` | Overlap 2: Start X | number | 0 | slider -360 to 360 |
| `T3Ov2RotFromY` | Overlap 2: Start Y | number | 0 | slider -360 to 360 |
| `T3Ov2RotFromZ` | Overlap 2: Start Z | number | 0 | slider -360 to 360 |
| `T3Ov2RotToX` | Overlap 2: End X | number | 0 | slider -360 to 360 |
| `T3Ov2RotToY` | Overlap 2: End Y | number | 0 | slider -360 to 360 |
| `T3Ov2RotToZ` | Overlap 2: End Z | number | 0 | slider -360 to 360 |
| `T3Ov2OpacityFrom` | Overlap 2: Start Opacity | number | 1 | slider 0 to 1 |
| `T3Ov2OpacityTo` | Overlap 2: End Opacity | number | 1 | slider 0 to 1 |
| `T3Ov2BlurFrom` | Overlap 2: Start Blur | number | 0 | slider 0 to 0.2 |
| `T3Ov2BlurTo` | Overlap 2: End Blur | number | 0 | slider 0 to 0.2 |
| `T3Ov2TrackFrom` | Overlap 2: Start Tracking | number | 0 | slider -1 to 3 |
| `T3Ov2TrackTo` | Overlap 2: End Tracking | number | 0 | slider -1 to 3 |
| `T3Ov2Ease` | Overlap 2: Ease | choice | 6 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3Ov2EaseCurve` | Overlap 2: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3Ov3On` | Overlap 3: On | checkbox | 0 | 0 or 1 |
| `T3Ov3Prop` | Overlap 3: Property | choice | 0 | 0 Size, 1 Position, 2 Rotation, 3 Opacity, 4 Blur, 5 Tracking |
| `T3Ov3Pieces` | Overlap 3: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3Ov3Order` | Overlap 3: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3Ov3Start` | Overlap 3: Start Frame | integer | 0 | slider 0 to 250; at least 0 |
| `T3Ov3End` | Overlap 3: End Frame | integer | 30 | slider 0 to 250; at least 0 |
| `T3Ov3Offset` | Overlap 3: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3Ov3Stagger` | Overlap 3: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3Ov3SizeFrom` | Overlap 3: Start Size | number | 1 | slider 0 to 4 |
| `T3Ov3SizeTo` | Overlap 3: End Size | number | 1 | slider 0 to 4 |
| `T3Ov3PosFromX` | Overlap 3: Start X | number | 0 | slider -2 to 2 |
| `T3Ov3PosFromY` | Overlap 3: Start Y | number | 0 | slider -2 to 2 |
| `T3Ov3PosFromZ` | Overlap 3: Start Z | number | 0 | slider -2 to 2 |
| `T3Ov3PosToX` | Overlap 3: End X | number | 0 | slider -2 to 2 |
| `T3Ov3PosToY` | Overlap 3: End Y | number | 0 | slider -2 to 2 |
| `T3Ov3PosToZ` | Overlap 3: End Z | number | 0 | slider -2 to 2 |
| `T3Ov3RotFromX` | Overlap 3: Start X | number | 0 | slider -360 to 360 |
| `T3Ov3RotFromY` | Overlap 3: Start Y | number | 0 | slider -360 to 360 |
| `T3Ov3RotFromZ` | Overlap 3: Start Z | number | 0 | slider -360 to 360 |
| `T3Ov3RotToX` | Overlap 3: End X | number | 0 | slider -360 to 360 |
| `T3Ov3RotToY` | Overlap 3: End Y | number | 0 | slider -360 to 360 |
| `T3Ov3RotToZ` | Overlap 3: End Z | number | 0 | slider -360 to 360 |
| `T3Ov3OpacityFrom` | Overlap 3: Start Opacity | number | 1 | slider 0 to 1 |
| `T3Ov3OpacityTo` | Overlap 3: End Opacity | number | 1 | slider 0 to 1 |
| `T3Ov3BlurFrom` | Overlap 3: Start Blur | number | 0 | slider 0 to 0.2 |
| `T3Ov3BlurTo` | Overlap 3: End Blur | number | 0 | slider 0 to 0.2 |
| `T3Ov3TrackFrom` | Overlap 3: Start Tracking | number | 0 | slider -1 to 3 |
| `T3Ov3TrackTo` | Overlap 3: End Tracking | number | 0 | slider -1 to 3 |
| `T3Ov3Ease` | Overlap 3: Ease | choice | 6 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3Ov3EaseCurve` | Overlap 3: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3Ov4On` | Overlap 4: On | checkbox | 0 | 0 or 1 |
| `T3Ov4Prop` | Overlap 4: Property | choice | 0 | 0 Size, 1 Position, 2 Rotation, 3 Opacity, 4 Blur, 5 Tracking |
| `T3Ov4Pieces` | Overlap 4: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3Ov4Order` | Overlap 4: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3Ov4Start` | Overlap 4: Start Frame | integer | 0 | slider 0 to 250; at least 0 |
| `T3Ov4End` | Overlap 4: End Frame | integer | 30 | slider 0 to 250; at least 0 |
| `T3Ov4Offset` | Overlap 4: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3Ov4Stagger` | Overlap 4: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3Ov4SizeFrom` | Overlap 4: Start Size | number | 1 | slider 0 to 4 |
| `T3Ov4SizeTo` | Overlap 4: End Size | number | 1 | slider 0 to 4 |
| `T3Ov4PosFromX` | Overlap 4: Start X | number | 0 | slider -2 to 2 |
| `T3Ov4PosFromY` | Overlap 4: Start Y | number | 0 | slider -2 to 2 |
| `T3Ov4PosFromZ` | Overlap 4: Start Z | number | 0 | slider -2 to 2 |
| `T3Ov4PosToX` | Overlap 4: End X | number | 0 | slider -2 to 2 |
| `T3Ov4PosToY` | Overlap 4: End Y | number | 0 | slider -2 to 2 |
| `T3Ov4PosToZ` | Overlap 4: End Z | number | 0 | slider -2 to 2 |
| `T3Ov4RotFromX` | Overlap 4: Start X | number | 0 | slider -360 to 360 |
| `T3Ov4RotFromY` | Overlap 4: Start Y | number | 0 | slider -360 to 360 |
| `T3Ov4RotFromZ` | Overlap 4: Start Z | number | 0 | slider -360 to 360 |
| `T3Ov4RotToX` | Overlap 4: End X | number | 0 | slider -360 to 360 |
| `T3Ov4RotToY` | Overlap 4: End Y | number | 0 | slider -360 to 360 |
| `T3Ov4RotToZ` | Overlap 4: End Z | number | 0 | slider -360 to 360 |
| `T3Ov4OpacityFrom` | Overlap 4: Start Opacity | number | 1 | slider 0 to 1 |
| `T3Ov4OpacityTo` | Overlap 4: End Opacity | number | 1 | slider 0 to 1 |
| `T3Ov4BlurFrom` | Overlap 4: Start Blur | number | 0 | slider 0 to 0.2 |
| `T3Ov4BlurTo` | Overlap 4: End Blur | number | 0 | slider 0 to 0.2 |
| `T3Ov4TrackFrom` | Overlap 4: Start Tracking | number | 0 | slider -1 to 3 |
| `T3Ov4TrackTo` | Overlap 4: End Tracking | number | 0 | slider -1 to 3 |
| `T3Ov4Ease` | Overlap 4: Ease | choice | 6 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3Ov4EaseCurve` | Overlap 4: Ease Curve | string | "0.65 0 0.35 1" | text |

**Out page**

| ID | Control | Kind | Default | Range or choices |
|---|---|---|---|---|
| `T3OutOffset` | Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3OutOpacityOn` | Opacity: On | checkbox | 0 | 0 or 1 |
| `T3OutOpacityPieces` | Opacity: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3OutOpacityOrder` | Opacity: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3OutOpacityStart` | Opacity: Start Frame | integer | 90 | slider 0 to 250; at least 0 |
| `T3OutOpacityEnd` | Opacity: End Frame | integer | 115 | slider 0 to 250; at least 0 |
| `T3OutOpacityOffset` | Opacity: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3OutOpacityStagger` | Opacity: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3OutOpacityTo` | Opacity: End Value | number | 0 | slider 0 to 1 |
| `T3OutOpacityEase` | Opacity: Ease | choice | 1 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3OutOpacityEaseCurve` | Opacity: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3OutBlurOn` | Blur: On | checkbox | 0 | 0 or 1 |
| `T3OutBlurPieces` | Blur: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3OutBlurOrder` | Blur: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3OutBlurStart` | Blur: Start Frame | integer | 90 | slider 0 to 250; at least 0 |
| `T3OutBlurEnd` | Blur: End Frame | integer | 115 | slider 0 to 250; at least 0 |
| `T3OutBlurOffset` | Blur: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3OutBlurStagger` | Blur: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3OutBlurTo` | Blur: End Value | number | 0.1 | slider 0 to 0.2 |
| `T3OutBlurEase` | Blur: Ease | choice | 1 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3OutBlurEaseCurve` | Blur: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3OutPosOn` | Position: On | checkbox | 0 | 0 or 1 |
| `T3OutPosPieces` | Position: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3OutPosOrder` | Position: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3OutPosStart` | Position: Start Frame | integer | 90 | slider 0 to 250; at least 0 |
| `T3OutPosEnd` | Position: End Frame | integer | 115 | slider 0 to 250; at least 0 |
| `T3OutPosOffset` | Position: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3OutPosStagger` | Position: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3OutPosToX` | Position: End X | number | 0 | slider -2 to 2 |
| `T3OutPosToY` | Position: End Y | number | 0.6 | slider -2 to 2 |
| `T3OutPosToZ` | Position: End Z | number | 0 | slider -2 to 2 |
| `T3OutPosEase` | Position: Ease | choice | 4 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3OutPosEaseCurve` | Position: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3OutSizeOn` | Size: On | checkbox | 0 | 0 or 1 |
| `T3OutSizePieces` | Size: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3OutSizeOrder` | Size: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3OutSizeStart` | Size: Start Frame | integer | 90 | slider 0 to 250; at least 0 |
| `T3OutSizeEnd` | Size: End Frame | integer | 115 | slider 0 to 250; at least 0 |
| `T3OutSizeOffset` | Size: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3OutSizeStagger` | Size: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3OutSizeTo` | Size: End Value | number | 0 | slider 0 to 4 |
| `T3OutSizeEase` | Size: Ease | choice | 22 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3OutSizeEaseCurve` | Size: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3OutTrackOn` | Tracking: On | checkbox | 0 | 0 or 1 |
| `T3OutTrackPieces` | Tracking: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3OutTrackOrder` | Tracking: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3OutTrackStart` | Tracking: Start Frame | integer | 90 | slider 0 to 250; at least 0 |
| `T3OutTrackEnd` | Tracking: End Frame | integer | 115 | slider 0 to 250; at least 0 |
| `T3OutTrackOffset` | Tracking: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3OutTrackStagger` | Tracking: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3OutTrackTo` | Tracking: End Value | number | 2 | slider -1 to 3 |
| `T3OutTrackEase` | Tracking: Ease | choice | 4 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3OutTrackEaseCurve` | Tracking: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3OutRotOn` | Rotation: On | checkbox | 0 | 0 or 1 |
| `T3OutRotPieces` | Rotation: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3OutRotOrder` | Rotation: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3OutRotStart` | Rotation: Start Frame | integer | 90 | slider 0 to 250; at least 0 |
| `T3OutRotEnd` | Rotation: End Frame | integer | 115 | slider 0 to 250; at least 0 |
| `T3OutRotOffset` | Rotation: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3OutRotStagger` | Rotation: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3OutRotToX` | Rotation: End X | number | -90 | slider -360 to 360 |
| `T3OutRotToY` | Rotation: End Y | number | 0 | slider -360 to 360 |
| `T3OutRotToZ` | Rotation: End Z | number | 0 | slider -360 to 360 |
| `T3OutRotEase` | Rotation: Ease | choice | 22 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3OutRotEaseCurve` | Rotation: Ease Curve | string | "0.65 0 0.35 1" | text |
| `T3OutExplodeOn` | Explosion: On | checkbox | 0 | 0 or 1 |
| `T3OutExplodePieces` | Explosion: Animate | choice | 0 | 0 Letters, 1 Words, 2 Lines |
| `T3OutExplodeOrder` | Explosion: Order | choice | 0 | 0 to 5: the orders in section 4 |
| `T3OutExplodeStart` | Explosion: Start Frame | integer | 90 | slider 0 to 250; at least 0 |
| `T3OutExplodeEnd` | Explosion: End Frame | integer | 115 | slider 0 to 250; at least 0 |
| `T3OutExplodeOffset` | Explosion: Animation Offset | integer | 0 | slider -120 to 120; allowed -10000 to 10000 |
| `T3OutExplodeStagger` | Explosion: Stagger % | number | 30 | slider 0 to 200; at least 0 |
| `T3OutExplodeTo` | Explosion: End Value | number | 1.5 | slider 0 to 3 |
| `T3OutExplodeDamping` | Explosion: Damping | number | 0 | slider 0 to 8; at least 0 |
| `T3OutExplodeVariance` | Explosion: Variance | number | 0.35 | 0 to 1 |
| `T3OutExplodeSpinX` | Explosion: Spin X | number | 180 | slider 0 to 720 |
| `T3OutExplodeSpinY` | Explosion: Spin Y | number | 180 | slider 0 to 720 |
| `T3OutExplodeSpinZ` | Explosion: Spin Z | number | 240 | slider 0 to 1440 |
| `T3OutExplodePreRoll` | Explosion: Pre-Roll | integer | 0 | slider 0 to 250; at least 0 |
| `T3OutExplodeReverse` | Explosion: Reverse | checkbox | 0 | 0 or 1 |
| `T3OutExplodeEase` | Explosion: Ease | choice | 4 | 0 Linear, 1 In Quad, 2 Out Quad, 3 In Out Quad, 4 In Cubic, 5 Out Cubic, 6 In Out Cubic, 7 In Quart, 8 Out Quart, 9 In Out Quart, 10 In Quint, 11 Out Quint, 12 In Out Quint, 13 In Sine, 14 Out Sine, 15 In Out Sine, 16 In Expo, 17 Out Expo, 18 In Out Expo, 19 In Circ, 20 Out Circ, 21 In Out Circ, 22 In Back, 23 Out Back, 24 In Out Back, 25 In Elastic, 26 Out Elastic, 27 In Out Elastic, 28 In Bounce, 29 Out Bounce, 30 In Out Bounce, 31 Custom |
| `T3OutExplodeEaseCurve` | Explosion: Ease Curve | string | "0.65 0 0.35 1" | text |

**Effects page**

| ID | Control | Kind | Default | Range or choices |
|---|---|---|---|---|
| `T3FloatOn` | Float | checkbox | 0 | 0 or 1 |
| `T3FloatPieces` | Float: Float By | choice | 0 | 0 Letters, 1 Words, 2 Lines, 3 Whole Text |
| `T3FloatStyle` | Float: Float Style | choice | 0 | 0 Random, 1 Wave Left to Right, 2 Wave Right to Left, 3 Wave from the Middle, 4 Together |
| `T3FloatAmount` | Float: Float Amount | number | 1 | slider 0 to 3; at least 0 |
| `T3FloatRotation` | Float: Float Rotation | number | 1 | slider 0 to 3; at least 0 |
| `T3FloatSpeed` | Float: Float Speed | number | 1 | slider 0 to 3; at least 0 |
| `T3FloatX` | Float Details: Float X | number | 4 | slider 0 to 30; at least 0 |
| `T3FloatY` | Float Details: Float Y | number | 9 | slider 0 to 30; at least 0 |
| `T3FloatZ` | Float Details: Float Z | number | 8 | slider 0 to 30; at least 0 |
| `T3FloatRotX` | Float Details: Float Rotation X | number | 4.5 | slider 0 to 45; at least 0 |
| `T3FloatRotY` | Float Details: Float Rotation Y | number | 7 | slider 0 to 45; at least 0 |
| `T3FloatRotZ` | Float Details: Float Rotation Z | number | 3 | slider 0 to 45; at least 0 |
| `T3FloatWave` | Float Details: Wave Length | number | 6 | slider 1 to 20; at least 0 |
| `T3FloatPace` | Float Details: Pace Variation | number | 1 | slider 0 to 2; at least 0 |
| `T3FloatRipple` | Float Details: Ripple | number | 0.35 | slider 0 to 1; at least 0 |
| `T3FloatEaseIn` | Float Details: Ease In (seconds) | number | 0 | slider 0 to 5; at least 0 |
| `T3FloatSeed` | Float Details: Float Seed | integer | 0 | slider 0 to 100; at least 0 |
| `T3ShakeOn` | Shake | checkbox | 0 | 0 or 1 |
| `T3ShakePieces` | Shake: Shake By | choice | 3 | 0 Letters, 1 Words, 2 Lines, 3 Whole Text |
| `T3ShakeAmount` | Shake: Shake Amount | number | 6 | slider 0 to 30; at least 0 |
| `T3ShakeRotation` | Shake: Shake Rotation | number | 3 | slider 0 to 30; at least 0 |
| `T3ShakeSpeed` | Shake: Shake Speed | number | 12 | slider 0 to 30; at least 0 |
| `T3ShakeSmooth` | Shake: Smoothness | number | 0.5 | slider 0 to 1; at least 0 |
| `T3ShakeSeed` | Shake: Shake Seed | integer | 0 | slider 0 to 100; at least 0 |
| `T3DripOn` | Drip | checkbox | 0 | 0 or 1 |
| `T3DripAmount` | Drip: Drips | number | 1 | slider 0 to 3; at least 0 |
| `T3DripLength` | Drip: Drip Length | number | 80 | slider 0 to 200; at least 0 |
| `T3DripWidth` | Drip: Drip Width | number | 1 | slider 0 to 2; at least 0 |
| `T3DripVariation` | Drip: Length Variation | number | 0.6 | slider 0 to 1; at least 0 |
| `T3DripSpeed` | Drip: Drip Speed | number | 1 | slider 0 to 3; at least 0 |
| `T3DripStart` | Drip: Drip Start (seconds) | number | 0 | slider 0 to 10; at least 0 |
| `T3DripDrops` | Drip: Drops | number | 1 | slider 0 to 3; at least 0 |
| `T3DripSeed` | Drip: Drip Seed | integer | 0 | slider 0 to 100; at least 0 |
| `T3GlowFxOn` | Glow | checkbox | 0 | 0 or 1 |
| `T3GlowFxAmount` | Glow: Glow Amount | number | 1 | slider 0 to 3; at least 0 |
| `T3GlowFxSize` | Glow: Glow Size | number | 1 | slider 0 to 4; at least 0 |
| `T3GlowFxTextColors` | Glow: Text's Colors | checkbox | 1 | 0 or 1 |
| `GlowFxColor` (`GlowFxColorRed`, `GlowFxColorGreen`, `GlowFxColorBlue`) | Glow: Glow Color | color | [1, 0.82, 0.35] | red, green, blue from 0 to 1 |
| `T3FireOn` | Fire | checkbox | 0 | 0 or 1 |
| `T3FireInside` | Fire: Inside the Letters | checkbox | 0 | 0 or 1 |
| `T3FireFlames` | Fire: Flames | number | 1 | slider 0 to 2; at least 0 |
| `T3FireHeight` | Fire: Flame Height | number | 1 | slider 0 to 3; at least 0 |
| `T3FireEmbers` | Fire: Embers | number | 1 | slider 0 to 3; at least 0 |
| `T3FireSpeed` | Fire: Fire Speed | number | 1 | slider 0 to 3; at least 0 |
| `T3FireDirection` | Fire: Fire Direction | number | 90 | slider -180 to 180 |
| `T3FireCenter` | Fire: Center Effect | checkbox | 0 | 0 or 1 |
| `T3FireCenterX` | Fire: Center X | number | 0 | slider -50 to 50 |
| `T3FireCenterY` | Fire: Center Y | number | 0 | slider -100 to 100 |
| `T3FireCenterWidth` | Fire: Center Width | number | 30 | slider 0 to 100; at least 0 |
| `FireColor` (`FireColorRed`, `FireColorGreen`, `FireColorBlue`) | Fire: Fire Color | color | [1, 0.42, 0.06] | red, green, blue from 0 to 1 |
| `T3FrostOn` | Frost | checkbox | 0 | 0 or 1 |
| `T3FrostInside` | Frost: Inside the Letters | checkbox | 0 | 0 or 1 |
| `T3FrostMist` | Frost: Mist | number | 1 | slider 0 to 2; at least 0 |
| `T3FrostHeight` | Frost: Mist Reach | number | 1 | slider 0 to 3; at least 0 |
| `T3FrostSnow` | Frost: Snow | number | 1 | slider 0 to 3; at least 0 |
| `T3FrostSpeed` | Frost: Frost Speed | number | 1 | slider 0 to 3; at least 0 |
| `T3FrostDirection` | Frost: Frost Direction | number | -90 | slider -180 to 180 |
| `T3FrostCenter` | Frost: Center Effect | checkbox | 0 | 0 or 1 |
| `T3FrostCenterX` | Frost: Center X | number | 0 | slider -50 to 50 |
| `T3FrostCenterY` | Frost: Center Y | number | 0 | slider -100 to 100 |
| `T3FrostCenterWidth` | Frost: Center Width | number | 30 | slider 0 to 100; at least 0 |
| `FrostColor` (`FrostColorRed`, `FrostColorGreen`, `FrostColorBlue`) | Frost: Frost Color | color | [0.75, 0.92, 1] | red, green, blue from 0 to 1 |
| `T3SmokeOn` | Smoke | checkbox | 0 | 0 or 1 |
| `T3SmokeInside` | Smoke: Inside the Letters | checkbox | 0 | 0 or 1 |
| `T3SmokeAmount` | Smoke: Smoke Amount | number | 1 | slider 0 to 2; at least 0 |
| `T3SmokeHeight` | Smoke: Smoke Height | number | 1 | slider 0 to 3; at least 0 |
| `T3SmokeSpeed` | Smoke: Smoke Speed | number | 1 | slider 0 to 3; at least 0 |
| `T3SmokeDirection` | Smoke: Smoke Direction | number | 90 | slider -180 to 180 |
| `T3SmokeCenter` | Smoke: Center Effect | checkbox | 0 | 0 or 1 |
| `T3SmokeCenterX` | Smoke: Center X | number | 0 | slider -50 to 50 |
| `T3SmokeCenterY` | Smoke: Center Y | number | 0 | slider -100 to 100 |
| `T3SmokeCenterWidth` | Smoke: Center Width | number | 30 | slider 0 to 100; at least 0 |
| `SmokeColor` (`SmokeColorRed`, `SmokeColorGreen`, `SmokeColorBlue`) | Smoke: Smoke Color | color | [0.32, 0.32, 0.35] | red, green, blue from 0 to 1 |
| `T3ElectricOn` | Electric | checkbox | 0 | 0 or 1 |
| `T3ElectricInside` | Electric: Inside the Letters | checkbox | 0 | 0 or 1 |
| `T3ElectricAmount` | Electric: Electric Amount | number | 1 | slider 0 to 3; at least 0 |
| `T3ElectricReach` | Electric: Arc Reach | number | 1 | slider 0 to 3; at least 0 |
| `T3ElectricSpeed` | Electric: Flicker Speed | number | 1 | slider 0 to 3; at least 0 |
| `ElectricColor` (`ElectricColorRed`, `ElectricColorGreen`, `ElectricColorBlue`) | Electric: Electric Color | color | [0.45, 0.75, 1] | red, green, blue from 0 to 1 |
| `T3RaysOn` | Light Rays | checkbox | 0 | 0 or 1 |
| `T3RaysAmount` | Light Rays: Ray Amount | number | 1 | slider 0 to 3; at least 0 |
| `T3RaysLength` | Light Rays: Ray Length | number | 1 | slider 0 to 3; at least 0 |
| `T3RaysDirection` | Light Rays: Ray Direction | number | 90 | slider -180 to 180 |
| `T3RaysCenter` | Light Rays: Center Effect | checkbox | 0 | 0 or 1 |
| `T3RaysCenterX` | Light Rays: Center X | number | 0 | slider -50 to 50 |
| `T3RaysCenterY` | Light Rays: Center Y | number | 0 | slider -100 to 100 |
| `T3RaysCenterWidth` | Light Rays: Center Width | number | 0 | slider 0 to 100; at least 0 |
| `RaysColor` (`RaysColorRed`, `RaysColorGreen`, `RaysColorBlue`) | Light Rays: Ray Color | color | [1, 0.92, 0.75] | red, green, blue from 0 to 1 |
| `T3ShineOn` | Shine | checkbox | 0 | 0 or 1 |
| `T3ShineAmount` | Shine: Shine Amount | number | 1 | slider 0 to 3; at least 0 |
| `T3ShineWidth` | Shine: Shine Width | number | 1 | slider 0 to 3; at least 0 |
| `T3ShineEvery` | Shine: Shine Every (seconds) | number | 2.5 | slider 0 to 10; at least 0 |
| `T3ShineDirection` | Shine: Shine Direction | number | -20 | slider -180 to 180 |
| `T3ShineCenter` | Shine: Center Effect | checkbox | 0 | 0 or 1 |
| `T3ShineCenterX` | Shine: Center X | number | 0 | slider -50 to 50 |
| `T3ShineCenterY` | Shine: Center Y | number | 0 | slider -100 to 100 |
| `T3ShineCenterWidth` | Shine: Center Width | number | 40 | slider 0 to 100; at least 0 |
| `ShineColor` (`ShineColorRed`, `ShineColorGreen`, `ShineColorBlue`) | Shine: Shine Color | color | [1, 1, 1] | red, green, blue from 0 to 1 |
| `T3SparkleOn` | Sparkles | checkbox | 0 | 0 or 1 |
| `T3SparkleAmount` | Sparkles: Sparkle Amount | number | 1 | slider 0 to 3; at least 0 |
| `T3SparkleSize` | Sparkles: Sparkle Size | number | 1 | slider 0 to 3; at least 0 |
| `T3SparkleSpeed` | Sparkles: Twinkle Speed | number | 1 | slider 0 to 3; at least 0 |
| `SparkleColor` (`SparkleColorRed`, `SparkleColorGreen`, `SparkleColorBlue`) | Sparkles: Sparkle Color | color | [1, 1, 1] | red, green, blue from 0 to 1 |
| `T3GlitchOn` | Glitch | checkbox | 0 | 0 or 1 |
| `T3GlitchAmount` | Glitch: Glitch Amount | number | 1 | slider 0 to 3; at least 0 |
| `T3GlitchFrequency` | Glitch: Glitch Frequency | number | 1 | slider 0 to 3; at least 0 |
| `T3GlitchDirection` | Glitch: Glitch Direction | number | 0 | slider -180 to 180 |
| `T3DustOn` | Dust | checkbox | 0 | 0 or 1 |
| `T3DustAmount` | Dust: Dust Amount | number | 1 | slider 0 to 3; at least 0 |
| `T3DustSize` | Dust: Dust Size | number | 1 | slider 0 to 3; at least 0 |
| `T3DustSpeed` | Dust: Dust Speed | number | 1 | slider 0 to 3; at least 0 |
| `T3DustDirection` | Dust: Dust Direction | number | 60 | slider -180 to 180 |
| `T3DustCenter` | Dust: Center Effect | checkbox | 0 | 0 or 1 |
| `T3DustCenterX` | Dust: Center X | number | 0 | slider -50 to 50 |
| `T3DustCenterY` | Dust: Center Y | number | 0 | slider -100 to 100 |
| `T3DustCenterWidth` | Dust: Center Width | number | 30 | slider 0 to 100; at least 0 |
| `DustColor` (`DustColorRed`, `DustColorGreen`, `DustColorBlue`) | Dust: Dust Color | color | [1, 0.93, 0.82] | red, green, blue from 0 to 1 |

**Material page**

| ID | Control | Kind | Default | Range or choices |
|---|---|---|---|---|
| `LinkColors` | Color: Link Colors | checkbox | 1 | 0 or 1 |
| `FaceColor` (`FaceColorRed`, `FaceColorGreen`, `FaceColorBlue`) | Color: Face Color | color | [1, 1, 1] | red, green, blue from 0 to 1 |
| `SideColor` (`SideColorRed`, `SideColorGreen`, `SideColorBlue`) | Color: Side Color | color | [0.45, 0.5, 0.6] | red, green, blue from 0 to 1 |
| `T3Roughness` | Surface: Roughness | number | 0.35 | 0 to 1 |
| `T3Metal` | Surface: Metalness | number | 0 | 0 to 1 |
| `T3Coat` | Surface: Clear Coat | number | 0.4 | 0 to 1 |
| `T3Emission` | Surface: Emission | number | 0 | slider 0 to 1; at least 0 |
| `T3CoatRough` | Surface Details: Coat Roughness | number | 0.06 | 0 to 1 |
| `T3Specular` | Surface Details: Reflectivity | number | 1 | slider 0 to 1; at least 0 |
| `T3Bump` | Wear: Face Bump | number | 0 | slider 0 to 1; allowed 0 to 4 |
| `T3Scratches` | Wear: Scratches | number | 0 | 0 to 1 |
| `T3Smudges` | Wear: Smudges | number | 0.15 | slider 0 to 0.6; allowed 0 to 1 |
| `T3BumpStyle` | Wear Details: Bump Style | choice | 0 | 0 Hammered, 1 Smooth |
| `T3BumpSize` | Wear Details: Bump Size | number | 1.5 | slider 0.2 to 4; at least 0.05 |
| `T3BumpDetail` | Wear Details: Bump Detail | integer | 1 | slider 1 to 8; at least 1 |
| `T3SideBump` | Wear Details: Side Bump | number | 0 | slider 0 to 1; allowed 0 to 4 |
| `T3ScratchCount` | Wear Details: Scratch Count | number | 14 | slider 2 to 40; at least 0.5 |
| `T3ScratchLength` | Wear Details: Scratch Length | number | 1 | slider 0.2 to 3; at least 0.05 |
| `T3ScratchWidth` | Wear Details: Scratch Width | number | 1 | slider 0.3 to 3; at least 0.05 |
| `T3ScratchAngle` | Wear Details: Scratch Angle | number | 25 | slider -180 to 180 |
| `T3ScratchSeed` | Wear Details: Scratch Seed | number | 0 | slider 0 to 100 |
| `T3SmudgeSize` | Wear Details: Smudge Size | number | 1 | slider 0.2 to 4; at least 0.05 |
| `T3SmudgeSeed` | Wear Details: Smudge Seed | number | 0 | slider 0 to 100 |
| `T3EdgeGlow` | Bloom and Edge Glow: Edge Glow | number | 0 | slider 0 to 3; at least 0 |
| `T3Glow` | Bloom and Edge Glow: Bloom | number | 0 | slider 0 to 3; at least 0 |
| `EdgeColor` (`EdgeColorRed`, `EdgeColorGreen`, `EdgeColorBlue`) | Bloom and Edge Details: Edge Color | color | [1, 1, 1] | red, green, blue from 0 to 1 |
| `T3EdgeWidth` | Bloom and Edge Details: Edge Width | number | 2 | slider 0.5 to 10; at least 0 |
| `T3EdgeSoft` | Bloom and Edge Details: Edge Softness | number | 6 | slider 0 to 30; at least 0 |
| `T3GlowSize` | Bloom and Edge Details: Bloom Size | number | 20 | slider 1 to 100; at least 0 |
| `T3GlowThreshold` | Bloom and Edge Details: Bloom Threshold | number | 0.7 | slider 0 to 1; at least 0 |

**Camera page**

| ID | Control | Kind | Default | Range or choices |
|---|---|---|---|---|
| `T3CamDistance` | Camera: Distance | number | 4.8 | slider 0.1 to 20; at least 0.1 |
| `T3CamFov` | Camera: Field of View | number | 30 | slider 5 to 100; allowed 1 to 170 |
| `T3CamOrbit` | Camera: Orbit | number | -18 | slider -180 to 180 |
| `T3CamTilt` | Camera: Tilt | number | 10 | -89 to 89 |
| `T3CamTargetY` | Camera Details: Look At Height | number | 0 | slider -2 to 2 |
| `T3CamDrift` | Camera Details: Orbit Drift (over clip) | number | 0 | slider -90 to 90 |
| `T3CamPush` | Camera Details: Push In % (over clip) | number | 0 | slider -50 to 50; allowed -90 to 90 |
| `ofxMotionBlur` | Render Quality: Motion Blur | checkbox | 0 | 0 or 1 |
| `BlurQuality` | Render Quality: Blur Quality | integer | 4 | slider 1 to 16; allowed 1 to 64 |
| `ofxShutterAngle` | Render Quality: Shutter Angle | number | 180 | slider 0 to 360; allowed 0 to 720 |
| `EdgeSmoothing` | Render Quality: Edge Smoothing | integer | 2 | slider 1 to 4; allowed 1 to 8 |
| `T3HoldStill` | Render Quality: Reuse Still Frames | checkbox | 1 | 0 or 1 |

**Light page**

| ID | Control | Kind | Default | Range or choices |
|---|---|---|---|---|
| `T3KeyIntensity` | Key Light | number | 0.9 | slider 0 to 2; at least 0 |
| `KeyColor` (`KeyColorRed`, `KeyColorGreen`, `KeyColorBlue`) | Key Light: Key Color | color | [1, 1, 1] | red, green, blue from 0 to 1 |
| `T3KeyAngle` | Key Light: Key Angle | number | -35 | slider -180 to 180 |
| `T3KeyHeight` | Key Light: Key Height | number | 40 | slider -10 to 90; allowed -89 to 89 |
| `T3KeySpread` | Key Details: Key Spread | number | 70 | slider 10 to 170; allowed 1 to 179 |
| `T3KeyFalloff` | Key Details: Key Edge Softness | number | 20 | slider 0 to 90; at least 0 |
| `T3Shadows` | Shadows | checkbox | 1 | 0 or 1 |
| `T3FloorMode` | Shadows: Floor | choice | 0 | 0 Off, 1 Shadow Only, 2 Visible |
| `T3WallMode` | Shadows: Wall | choice | 0 | 0 Off, 1 Shadow Only, 2 Visible |
| `T3ShadowDarkness` | Shadows: Shadow Darkness | number | 0.6 | 0 to 1 |
| `T3ShadowSoftness` | Shadows: Shadow Softness | number | 0.015 | slider 0 to 0.05; at least 0 |
| `T3FloorGap` | Floor and Wall Details: Floor Gap | number | 0.15 | slider -1 to 1 |
| `FloorColor` (`FloorColorRed`, `FloorColorGreen`, `FloorColorBlue`) | Floor and Wall Details: Floor Color | color | [0.5, 0.5, 0.52] | red, green, blue from 0 to 1 |
| `T3WallDistance` | Floor and Wall Details: Wall Distance | number | 0.4 | slider 0 to 3; at least 0 |
| `WallColor` (`WallColorRed`, `WallColorGreen`, `WallColorBlue`) | Floor and Wall Details: Wall Color | color | [0.5, 0.5, 0.52] | red, green, blue from 0 to 1 |
| `T3FillIntensity` | Fill Lights: Fill Light | number | 0.25 | slider 0 to 2; at least 0 |
| `T3AmbientIntensity` | Fill Lights: Ambient Light | number | 0.2 | slider 0 to 2; at least 0 |
| `T3UnderIntensity` | Fill Lights: Under Light | number | 0 | slider 0 to 2; at least 0 |
| `FillColor` (`FillColorRed`, `FillColorGreen`, `FillColorBlue`) | Fill Details: Fill Color | color | [1, 1, 1] | red, green, blue from 0 to 1 |
| `T3FillAngle` | Fill Details: Fill Angle | number | 28 | slider -180 to 180 |
| `UnderColor` (`UnderColorRed`, `UnderColorGreen`, `UnderColorBlue`) | Fill Details: Under Color | color | [1, 1, 1] | red, green, blue from 0 to 1 |
| `T3EnvIntensity` | Reflections | number | 1 | slider 0 to 3; at least 0 |
| `T3Strips` | Reflections: Light Strips | number | 0.6 | slider 0 to 1; at least 0 |
| `EnvironmentTop` (`EnvironmentTopRed`, `EnvironmentTopGreen`, `EnvironmentTopBlue`) | Environment Details: Environment Top | color | [0.7, 0.75, 0.8] | red, green, blue from 0 to 1 |
| `EnvironmentBottom` (`EnvironmentBottomRed`, `EnvironmentBottomGreen`, `EnvironmentBottomBlue`) | Environment Details: Environment Bottom | color | [0.04, 0.04, 0.05] | red, green, blue from 0 to 1 |
| `T3StripCount` | Environment Details: Strip Count | number | 20 | slider 2 to 60; at least 1 |
| `T3StripWidth` | Environment Details: Strip Width | number | 1 | slider 0.3 to 3; at least 0.05 |
| `T3EnvRotation` | Environment Details: Environment Rotation | number | 0 | slider -180 to 180 |

**Textures page**

| ID | Control | Kind | Default | Range or choices |
|---|---|---|---|---|
| `FaceTexture` | Face Texture | file | "" | a file path, or `textures/<file>` for a texture Textizo3D carries |
| `SideTexture` | Side Texture | file | "" | a file path, or `textures/<file>` for a texture Textizo3D carries |
| `TexMapping` | Texture Mapping | choice | 0 | 0 Whole Text, 1 Per Word, 2 Per Letter |
| `TexScale` | Texture Scale | number | 1 | slider 0 to 4; at least 0 |
| `FaceShader` | Face Shader | file | "" | a file path, or `textures/<file>` for a texture Textizo3D carries |
| `SideShader` | Side Shader | file | "" | a file path, or `textures/<file>` for a texture Textizo3D carries |
| `EnvImage` | Environment Image | file | "" | a file path, or `textures/<file>` for a texture Textizo3D carries |
| `EnvShader` | Environment Shader | file | "" | a file path, or `textures/<file>` for a texture Textizo3D carries |
| `ShaderSpeed` | Shader Speed | number | 1 | slider 0 to 3; at least 0 |
<!-- /controls -->

## 15. Example 1: a ready look

The first ready look, `Textizo3D-01A`: deep royal-blue glitter letters with navy sides and sharp highlights from a studio light, turned a little and seen slightly from below, blurring in letter by letter. Pasted as a new node, everything not listed is at its default.

<!-- example: Textizo3D-01A -->
```lua
{
	Tools = ordered() {
		Textizo3D1 = ofx.com.clipizo.textizo3dfx {
			Inputs = {
				Text = Input { Value = "ROYAL", },
				Font = Input { Value = "Barlow", },
				Style = Input { Value = "Black", },
				RotationX = Input { Value = -4, },
				RotationY = Input { Value = -10, },
				T3InOpacityOn = Input { Value = 1, },
				T3InOpacityEnd = Input { Value = 8, },
				T3InBlurOn = Input { Value = 1, },
				T3InBlurEnd = Input { Value = 12, },
				T3InSizeOn = Input { Value = 1, },
				T3InSizeEnd = Input { Value = 12, },
				T3InSizeFrom = Input { Value = 1.25, },
				ExtrusionDepth = Input { Value = 0.26, },
				BevelDepth = Input { Value = 0.03, },
				BevelWidth = Input { Value = 0.03, },
				LinkColors = Input { Value = 0, },
				FaceColorRed = Input { Value = 0.22, },
				FaceColorGreen = Input { Value = 0.38, },
				FaceColorBlue = Input { Value = 1, },
				SideColorRed = Input { Value = 0.03, },
				SideColorGreen = Input { Value = 0.06, },
				SideColorBlue = Input { Value = 0.25, },
				T3Roughness = Input { Value = 0.2, },
				T3Metal = Input { Value = 0.6, },
				T3CoatRough = Input { Value = 0.05, },
				T3Smudges = Input { Value = 0, },
				T3Glow = Input { Value = 0.35, },
				T3GlowSize = Input { Value = 30, },
				T3CamDistance = Input { Value = 4.6, },
				T3CamFov = Input { Value = 34, },
				T3CamOrbit = Input { Value = -8, },
				T3CamTilt = Input { Value = -10, },
				T3KeyIntensity = Input { Value = 1, },
				KeyColorRed = Input { Value = 0.9, },
				KeyColorGreen = Input { Value = 0.95, },
				KeyColorBlue = Input { Value = 1, },
				T3FillIntensity = Input { Value = 0.15, },
				T3AmbientIntensity = Input { Value = 0.1, },
				T3EnvIntensity = Input { Value = 0.7, },
				FaceTexture = Input { Value = "textures/diamond-glitter.jpg", },
				EnvImage = Input { Value = "textures/env-studio.hdr", },
				SparkleColorRed = Input { Value = 0.85, },
				SparkleColorGreen = Input { Value = 0.92, },
				SparkleColorBlue = Input { Value = 1, },
			},
			ViewInfo = OperatorInfo { Pos = { 0, 0 } },
		},
	},
	ActiveTool = "Textizo3D1"
}
```
<!-- /example: Textizo3D-01A -->

## 16. Example 2: a variation with animation

`Textizo3D-01B`: the same glitter look in gold on "LEVEL UP", set in Inter Black (a font Textizo3D carries). The letters blur, fade and pop in from left to right (frames 0 to 18: each letter about 6 frames, starting 2 frames after the one before), hold, and blur out by words at the end of a 5-second clip at 24 fps (frames 104 to 116), with motion blur on.

<!-- example: Textizo3D-01B -->
```lua
{
	Tools = ordered() {
		Textizo3D1 = ofx.com.clipizo.textizo3dfx {
			Inputs = {
				Text = Input { Value = "LEVEL UP", },
				Font = Input { Value = "Inter", },
				Style = Input { Value = "Black", },
				RotationX = Input { Value = -4, },
				RotationY = Input { Value = -10, },
				T3InOpacityOn = Input { Value = 1, },
				T3InOpacityEnd = Input { Value = 17, },
				T3InOpacityStagger = Input { Value = 40, },
				T3InBlurOn = Input { Value = 1, },
				T3InBlurEnd = Input { Value = 18, },
				T3InBlurStagger = Input { Value = 33.3, },
				T3InSizeOn = Input { Value = 1, },
				T3InSizeEnd = Input { Value = 18, },
				T3InSizeStagger = Input { Value = 33.3, },
				T3InSizeFrom = Input { Value = 0.6, },
				T3OutOpacityOn = Input { Value = 1, },
				T3OutOpacityPieces = Input { Value = 1, },
				T3OutOpacityStart = Input { Value = 104, },
				T3OutOpacityEnd = Input { Value = 116, },
				T3OutOpacityStagger = Input { Value = 0, },
				T3OutOpacityEase = Input { Value = 4, },
				T3OutBlurOn = Input { Value = 1, },
				T3OutBlurPieces = Input { Value = 1, },
				T3OutBlurStart = Input { Value = 104, },
				T3OutBlurEnd = Input { Value = 116, },
				T3OutBlurStagger = Input { Value = 0, },
				T3OutBlurEase = Input { Value = 4, },
				ExtrusionDepth = Input { Value = 0.26, },
				BevelDepth = Input { Value = 0.03, },
				BevelWidth = Input { Value = 0.03, },
				LinkColors = Input { Value = 0, },
				FaceColorRed = Input { Value = 1, },
				FaceColorGreen = Input { Value = 0.7843, },
				FaceColorBlue = Input { Value = 0.2392, },
				SideColorRed = Input { Value = 0.4196, },
				SideColorGreen = Input { Value = 0.2902, },
				SideColorBlue = Input { Value = 0.0627, },
				T3Roughness = Input { Value = 0.2, },
				T3Metal = Input { Value = 0.6, },
				T3CoatRough = Input { Value = 0.05, },
				T3Smudges = Input { Value = 0, },
				T3Glow = Input { Value = 0.35, },
				T3GlowSize = Input { Value = 30, },
				T3CamDistance = Input { Value = 4.6, },
				T3CamFov = Input { Value = 34, },
				T3CamOrbit = Input { Value = -8, },
				T3CamTilt = Input { Value = -10, },
				ofxMotionBlur = Input { Value = 1, },
				T3KeyIntensity = Input { Value = 1, },
				KeyColorRed = Input { Value = 1, },
				KeyColorGreen = Input { Value = 0.9451, },
				KeyColorBlue = Input { Value = 0.8392, },
				T3FillIntensity = Input { Value = 0.15, },
				T3AmbientIntensity = Input { Value = 0.1, },
				T3EnvIntensity = Input { Value = 0.7, },
				FaceTexture = Input { Value = "textures/diamond-glitter.jpg", },
				EnvImage = Input { Value = "textures/env-studio.hdr", },
				SparkleColorRed = Input { Value = 0.85, },
				SparkleColorGreen = Input { Value = 0.92, },
				SparkleColorBlue = Input { Value = 1, },
			},
			ViewInfo = OperatorInfo { Pos = { 0, 0 } },
		},
	},
	ActiveTool = "Textizo3D1"
}
```
<!-- /example: Textizo3D-01B -->

## 17. Using a preset in Resolve

- **As a new node:** on the Fusion page, click an empty spot in the Nodes area and paste the code (Ctrl+V, Mac: Cmd+V), or drag a `.setting` file onto the Nodes area.
- **Connect** the node to MediaOut1, or through a Merge over footage (Quick start, step 4). A clip connected to the node's own input becomes its background: the text draws over it.
- **On the Edit page,** put a Fusion Composition on the timeline (Effects > Toolbox > Effects > Fusion Composition), open it on the Fusion page, paste the node and connect it to MediaOut1. Or open the Fusion page on any clip and Merge the text over it.
- **On an existing Textizo3D node:** right-click the node and choose **Settings > Load…**, then pick the `.setting` file. Presets in Resolve's Settings folder are listed in that menu:
  - Windows: `%APPDATA%\Blackmagic Design\DaVinci Resolve\Support\Fusion\Settings`
  - Mac: `~/Library/Application Support/Blackmagic Design/DaVinci Resolve/Fusion/Settings`
  - Linux: `~/.local/share/DaVinciResolve/Fusion/Settings`
- **Your own text:** type it in the Inspector (Text page). The animation follows any length of text. On the Edit page the Text box applies when you click outside it; **Type Live...** (1.1, under the Look menu) opens a small box where the text shows in the viewer as you type.
- **Keep it as one of My Looks** (1.1): on the Text page's My Looks section, type a Look Name and click **Save as My Look**. The look (everything but the text) then shows in Browse Looks (Windows) and, after Resolve starts again, in the Look menu of every Textizo3D clip, also on the Edit page. A name used before saves over that look.
- **Play** the clip: an entrance's first frames are empty on purpose.

## 18. Troubleshooting

| Problem | Fix |
|---|---|
| Pasting does nothing | Copy the whole block, from the first `{` to the last `}`, and click an empty spot in the Nodes area before pasting. |
| Nothing appears, or Fusion reports an unknown tool | Textizo3D isn't installed, or Resolve wasn't restarted after installing it. |
| The text replaced my video | The node was pasted while another node was selected, so Fusion wired it in. Connect it through a Merge (Quick start, step 4), or connect the clip to the node's own input. |
| The text shows "TEXTIZO" | `Text` wasn't written. |
| The wrong font | The font or style name isn't installed: use a font from section 3, or install it. |
| Letters are cut off at the frame's edge | Lower `Size`, use a narrower font or two lines (section 3), or raise `T3CamDistance`. |
| Nothing moves | The rows' `...On` inputs are 0, or their frames are outside the clip. |
| The first frames are empty | The entrance starts there. Play the clip, or raise its rows' `Start`. |
| The text disappears early | An Out row's `Start` is too early for the clip: move the Out rows' frames to the clip's last second. |
| A texture or shader doesn't show | The path is wrong or the file isn't on this computer. Check the path; see Shader Status on the Textures page. |
| The text looks dark | Metal reflects its environment: raise `T3EnvIntensity` and `T3Strips`, lighten `EnvironmentTop`, or lower `T3Metal`. |
| The node's Inspector has a Page menu instead of tabs | Normal for a pasted node: pick a page from the menu. Nodes built by the kit's tool, or added with Add Tool, show tabs. |
| A new preset is not in the Settings menu | Use Settings > Load… and pick the file, or restart Resolve. |

## 19. Limits

- One node draws one text block (up to a few lines). For several titles, paste several nodes; for lines with their own timing, see section 20, and for words in space with a flying camera, section 21.
- The text moves with its rows. Keys are for Words Shown (section 4) and the camera (section 9); the user can keyframe any other control in Resolve afterwards.
- Letters are drawn one by one, left to right (section 3).
- Textures, environment images and shaders are files: the user's own must exist on the computer that renders. Textures Textizo3D carries (`textures/...`) are always there.
- The `Look` menu, `FontMenu` and `StyleMenu` are never written (section 2).
- There is no colour management: colours are drawn as written, lit, over a transparent background.

## 20. Lyrics and other timed lines (Fusion page)

Several Textizo3D nodes in one composition make a verse: one node for each line, or for each group of lines that come and go together. Each has its own words' keys, a Merge puts one over the other, and one camera can move them all. A node draws nothing before its first word, so every node stays in the composition from start to end.

1. **Get the second each word starts** (from the user, a transcript with word times or a subtitle file). Frame = round((the word's second - the second the composition starts at) x fps). Every node counts from the composition's first frame.
2. **Write each line's keys** (section 4) and In rows of 6 to 10 frames for one word, without an Opacity row when the words must hit a beat. Lines on screen together get their own `PositionY`: 0.9 apart at Size 1.
3. **Clear a line before another takes its place:** an Out Opacity row by lines (`Pieces` 2) over 4 to 8 frames that ends at or before the new line's first word.
4. **One camera:** the same splines for the camera inputs that move (section 9), the same values for the others, and `FitToFrame` 0. With TextizoFX's flat text in the same composition, see "Flat and 3D text under one camera" below.

Two lines, their words on frames 6 and 20, then 34 and 46, gone by frame 108, with a camera that turns and comes closer:

```lua
{
	Tools = ordered() {
		Line1 = ofx.com.clipizo.textizo3dfx {
			Inputs = {
				Text = Input { Value = "EVERY WORD", },
				Font = Input { Value = "Anton", },
				Style = Input { Value = "Regular", },
				FitToFrame = Input { Value = 0, },
				PositionY = Input { Value = 0.45, },
				T3InSync = Input { Value = 1, },
				T3InSyncWords = Input { SourceOp = "Line1Words", Source = "Value", },
				T3InSizeOn = Input { Value = 1, },
				T3InSizePieces = Input { Value = 1, },
				T3InSizeEnd = Input { Value = 8, },
				T3InSizeFrom = Input { Value = 1.2, },
				T3InSizeEase = Input { Value = 5, },
				T3OutOpacityOn = Input { Value = 1, },
				T3OutOpacityPieces = Input { Value = 2, },
				T3OutOpacityStart = Input { Value = 100, },
				T3OutOpacityEnd = Input { Value = 108, },
				T3CamOrbit = Input { SourceOp = "CameraOrbit", Source = "Value", },
				T3CamDistance = Input { SourceOp = "CameraDistance", Source = "Value", },
			},
			ViewInfo = OperatorInfo { Pos = { 0, 0 } },
		},
		Line1Words = BezierSpline {
			KeyFrames = {
				[0] = { 0, Flags = { Linear = true, }, },
				[6] = { 1, Flags = { Linear = true, }, },
				[20] = { 2, Flags = { Linear = true, }, },
			},
		},
		Line2 = ofx.com.clipizo.textizo3dfx {
			Inputs = {
				Text = Input { Value = "ON TIME", },
				Font = Input { Value = "Anton", },
				Style = Input { Value = "Regular", },
				FitToFrame = Input { Value = 0, },
				PositionY = Input { Value = -0.45, },
				T3InSync = Input { Value = 1, },
				T3InSyncWords = Input { SourceOp = "Line2Words", Source = "Value", },
				T3InSizeOn = Input { Value = 1, },
				T3InSizePieces = Input { Value = 1, },
				T3InSizeEnd = Input { Value = 8, },
				T3InSizeFrom = Input { Value = 1.2, },
				T3InSizeEase = Input { Value = 5, },
				T3OutOpacityOn = Input { Value = 1, },
				T3OutOpacityPieces = Input { Value = 2, },
				T3OutOpacityStart = Input { Value = 100, },
				T3OutOpacityEnd = Input { Value = 108, },
				T3CamOrbit = Input { SourceOp = "CameraOrbit", Source = "Value", },
				T3CamDistance = Input { SourceOp = "CameraDistance", Source = "Value", },
			},
			ViewInfo = OperatorInfo { Pos = { 0, 66 } },
		},
		Line2Words = BezierSpline {
			KeyFrames = {
				[0] = { 0, Flags = { Linear = true, }, },
				[34] = { 1, Flags = { Linear = true, }, },
				[46] = { 2, Flags = { Linear = true, }, },
			},
		},
		CameraOrbit = BezierSpline {
			KeyFrames = {
				[0] = { -30, RH = { 40, -30 }, },
				[119] = { 25, LH = { 79, 25 }, },
			},
		},
		CameraDistance = BezierSpline {
			KeyFrames = {
				[0] = { 5.4, Flags = { Linear = true, }, },
				[119] = { 4.4, Flags = { Linear = true, }, },
			},
		},
		Merge1 = Merge {
			Inputs = {
				Background = Input { SourceOp = "Line1", Source = "Output", },
				Foreground = Input { SourceOp = "Line2", Source = "Output", },
			},
			ViewInfo = OperatorInfo { Pos = { 110, 66 } },
		},
	},
	ActiveTool = "Merge1"
}
```

A third line needs `Line3`, `Line3Words` and a `Merge2` with `Merge1` as its Background and `Line3` as its Foreground, and so on. The last Merge goes to MediaOut1.

### Flat and 3D text under one camera

TextizoFX (flat text) and Textizo3D work side by side in one composition, for example small flat words over one big 3D word. Write TextizoFX's nodes by its own guide (github.com/Clipizo/textizofx_skill). The two have no camera in common, so the camera's keys go on a Transform node named `CAMERA` that is connected to nothing, and every text reads it through expressions. The camera of the whole video is then two curves the user can change by hand:

| `CAMERA` | Textizo3D | TextizoFX |
|---|---|---|
| `Size`: how close (1 as designed, 1.1 is 10% closer) | `T3CamDistance`: `4.8/CAMERA.Size` | `Size`: `1.4*CAMERA.Size`; `Center`: `Point(0.5, 0.5+0.3*CAMERA.Size)` |
| `Angle`: how far turned, in degrees | `T3CamOrbit`: `0+CAMERA.Angle` | `RotationY`: `0-CAMERA.Angle` |

4.8, 1.4 and 0 are each text's own values, and 0.3 is how far above the middle the flat text stands (minus for below). Write the value and the expression, as in the example, and `FitToFrame` 0 in every text, or it shrinks back as the camera comes closer.

- **More than one TextizoFX text:** never join TextizoFX nodes with Merges: not two of them on one Merge, not a Merge of its own for each, also not with a 3D text between them. Up to TextizoFX 1.5.7 that fails to render on Windows; 1.5.8 renders it, and the way below works in every version. Connect what lies under a TextizoFX node (the other text, or the Merge with the 3D text) to its Source instead. Textizo3D nodes can meet in a Merge.

- **Each text only on its own frames:** `EnabledRegion = TimeRegion { { Start = 54, End = 119 } },` as the first line of a text node and of its Merge. Outside them Fusion skips both, which keeps a long song fast. The lowest text gets none: on a frame where everything is skipped there is no picture at all, and the render stops with an error.
- **A push on a beat:** a key with the old value on the frame before the beat, the new value 2 to 5 frames later. Ease back before the next push, or come a little closer with each one until the big word.

Three flat words on frames 0, 18 and 36, a big one on frame 54, and a camera that turns and comes closer in two steps:

```lua
{
	Tools = ordered() {
		CAMERA = Transform {
			NameSet = true,
			Inputs = {
				Size = Input { SourceOp = "CameraSize", Source = "Value", },
				Angle = Input { SourceOp = "CameraAngle", Source = "Value", },
			},
			ViewInfo = OperatorInfo { Pos = { 0, -99 } },
		},
		CameraSize = BezierSpline {
			KeyFrames = {
				[0] = { 1, Flags = { Linear = true, }, },
				[71] = { 1, Flags = { Linear = true, }, },
				[76] = { 1.06, Flags = { Linear = true, }, },
				[89] = { 1.06, Flags = { Linear = true, }, },
				[94] = { 1.12, Flags = { Linear = true, }, },
			},
		},
		CameraAngle = BezierSpline {
			KeyFrames = {
				[0] = { 0, Flags = { Linear = true, }, },
				[62] = { 0, Flags = { Linear = true, }, },
				[68] = { 8, Flags = { Linear = true, }, },
				[80] = { 8, Flags = { Linear = true, }, },
				[86] = { 0, Flags = { Linear = true, }, },
			},
		},
		SmallText = ofx.com.clipizo.textizofx {
			Inputs = {
				StateVersion = Input { Value = 12, },
				StyledText = Input { Value = "STAY WITH ME", },
				TextEdited = Input { Value = 1, },
				Font = Input { Value = "Montserrat", },
				Style = Input { Value = "Black", },
				FitToFrame = Input { Value = 0, },
				Size = Input { Value = 1.4, Expression = "1.4*CAMERA.Size", },
				Center = Input { Value = { 0.5, 0.8 }, Expression = "Point(0.5, 0.5+0.3*CAMERA.Size)", },
				RotationY = Input { Value = 0, Expression = "0-CAMERA.Angle", },
				InSyncEnable = Input { Value = 1, },
				InSyncWords = Input { SourceOp = "SmallWords", Source = "Value", },
				InblurEnable = Input { Value = 1, },
				TextizoStore = Input { Value = "InblurFollower\t1\nInblurAnimationEnd\t5\nInblurStagger\t0\nInblurStartValue\t0.08\nRowExtrasKept\t2\n", },
			},
			ViewInfo = OperatorInfo { Pos = { 0, 0 } },
		},
		SmallWords = BezierSpline {
			KeyFrames = {
				[0] = { 1, Flags = { Linear = true, }, },
				[18] = { 2, Flags = { Linear = true, }, },
				[36] = { 3, Flags = { Linear = true, }, },
			},
		},
		BigText = ofx.com.clipizo.textizo3dfx {
			EnabledRegion = TimeRegion { { Start = 54, End = 119 } },
			Inputs = {
				Text = Input { Value = "TONIGHT", },
				Font = Input { Value = "Anton", },
				Style = Input { Value = "Regular", },
				Size = Input { Value = 1.7, },
				FitToFrame = Input { Value = 0, },
				PositionY = Input { Value = -0.2, },
				T3CamDistance = Input { Value = 4.8, Expression = "4.8/CAMERA.Size", },
				T3CamOrbit = Input { Value = 0, Expression = "0+CAMERA.Angle", },
				T3CamTilt = Input { Value = -8, },
				T3InSync = Input { Value = 1, },
				T3InSyncWords = Input { SourceOp = "BigWords", Source = "Value", },
				T3InSizeOn = Input { Value = 1, },
				T3InSizePieces = Input { Value = 1, },
				T3InSizeEnd = Input { Value = 7, },
				T3InSizeFrom = Input { Value = 1.5, },
				T3InSizeEase = Input { Value = 5, },
			},
			ViewInfo = OperatorInfo { Pos = { 0, 66 } },
		},
		BigWords = BezierSpline {
			KeyFrames = {
				[0] = { 0, Flags = { Linear = true, }, },
				[54] = { 1, Flags = { Linear = true, }, },
			},
		},
		Merge1 = Merge {
			EnabledRegion = TimeRegion { { Start = 54, End = 119 } },
			Inputs = {
				Background = Input { SourceOp = "SmallText", Source = "Output", },
				Foreground = Input { SourceOp = "BigText", Source = "Output", },
			},
			ViewInfo = OperatorInfo { Pos = { 110, 66 } },
		},
	},
	ActiveTool = "Merge1"
}
```

**If you can run scripts in Resolve** (Python; `comp` is the composition, open on the Fusion page):

```python
import builtins, collections
builtins.OrderedDict = collections.OrderedDict   # readstring needs this name, also when your code is an imported module
resolve.OpenPage("fusion")            # on the Edit page Paste does nothing
comp.CurrentFrame.FlowView.Select()   # nothing selected: else the selected node goes into the first pasted one's Source
comp.Paste(bmd.readstring(text))      # text: the whole file. comp.Paste(text) pastes nothing
comp.FindTool("MediaOut1").ConnectInput("Input", comp.FindTool("Merge1"))
```

`bmd` is there in a script Resolve runs itself (its Console, Workspace > Scripts). Elsewhere, Resolve's own MCP server included, put `import DaVinciResolveScript as bmd` first. With that server, paste with its tool `run_script_unsafe` and a `timeout` of 120 or more: `run_script` can't open your file, and the usual 15 seconds can be shorter than the paste.

To time a node that is already there, set all its keys at once:

```python
node.SetInput("T3InSync", 1)
node.AddModifier("T3InSyncWords", "BezierSpline")
keys = {0: {1: 0, "Flags": {"Linear": True}}}
for number, frame in enumerate([6, 20], 1):       # the frame each word starts at
    keys[frame] = {1: number, "Flags": {"Linear": True}}
node.T3InSyncWords.GetConnectedOutput().GetTool().SetKeyFrames(keys, True)
```

`AddModifier` puts a key of its own at the playhead's frame, and `True` takes it away again. Left there, it changes how many words show from that frame on.

- Fusion renames the splines it pastes, so `comp.FindTool("Line1Words")` finds nothing. Get them through the input they drive: `comp.FindTool("Line1").T3InSyncWords.GetConnectedOutput().GetTool()`.
- Frame 0 of the composition is the first frame of its clip. At 24 fps, a word at second 13 of the song, in a clip that starts at second 12, is on frame 24.
- `timeline.InsertFusionCompositionIntoTimeline()` moves what is already on the timeline back by the new clip's length, the song too. Put the Fusion clip in first, or check afterwards where the song starts.

Look at a few frames before you say it is done: one inside each line's words, one with all lines, one after the last exit.

## 21. Fly through the words (a camera flight for a song)

The words of a song stand in a 3D space, and one camera flies from word to word on the beat, through the letters. The letters are plain metal in a dark hall with a glossy floor; all the colour comes from light. Every word waits in the dark and its light goes on exactly on its frame. With a picture of another look (plaster, plastic, paper, gold), the same flight takes that look (6 below). This is what to use for a lyric video with "real 3D camera moves", "flying through text" or "words in space".

`tools/textizo3d_flight.py` does the work: it takes the frame of every word and drum hit, places the words, plans the camera, the lights, the reflections, the focus and the motion blur, and writes the whole composition as one `.setting`. Don't work out camera keys yourself. It needs Python 3 and nothing else (the command is `python3` on a Mac). For a flight this section is all you need, together with the lines for scripts at the end of section 20. The tool is in the kit's `tools` folder (github.com/Clipizo/textizo3d_skill). If you have only this guide, or can't run Python, say so and offer a verse with one camera (section 20) instead.

### 1. Write the song down

Save it as `my-presets/<song>.json`. `fps` is the timeline's frame rate. Give every time as a **frame of the song** (its first frame is 0); `start` is the song frame the composition starts on, `end` the one it stops before.

```json
{
 "fps": 30, "start": 0, "end": 570,
 "kicks": [255, 270, 285, 300, 315, 330, 345, 360, 375, 390, 405, 420, 435, 480, 510], "claps": [84, 114, 144, 270, 300, 330, 360, 390, 420],
 "title": "NIGHT DRIVE",
 "lines": [
  {"words": [["EMPTY", 83], ["ROAD", 95], ["WINDOWS", 112], ["DOWN", 130]], "mood": "dark", "big": false},
  {"words": [["3", 195], ["2", 215], ["1", 235]], "each": true},
  {"words": [["PAINT", 255], ["THE", 262], ["SKY", 268], ["RED", 279]], "look": "red"},
  {"words": [["CLIMB", 346], ["TO", 353], ["THE", 358], ["TOP", 369]], "act": "tower"},
  {"words": [["WAIT!", 435, "heavy"], ["FEEL", 452], ["THAT", 467]], "look": "ice", "act": "freeze"}
 ]
}
```

- **`lines`**: one phrase each. Split a long one where the singer breathes. Otherwise the tool splits it at the longest pause it finds, and that can be in the middle of a phrase.
- **`words`**: every word that is sung, in order, with the frame it is sung on. For a word that must hit the beat that is where its vowel starts. The third value `"heavy"` makes a small word fat and bright, for a word that stands for itself ("WAIT!").
- **`kicks`, `claps`** (or snares): the camera comes closer on every kick while it is with a line, and the lights of the hall jump on both. Leave out no kick, but add none that isn't there.
- **`title`**: the song's name, alone in the dark until just before the first word. It needs about two seconds: start the composition early enough, or leave it out. It is made with TextizoFX when that is installed, otherwise with Textizo3D. For more control: `"title": {"text": "NIGHT DRIVE", "until": 65, "size": 0.8, "with": "Textizo3D"}` (`until` is the frame it is gone on).

**Where the frames come from.** Measure them, with the drums and the voice as separate files (any stem splitter makes them):

1. Line the separate files up with the song first. They can start a few hundredths of a second later.
2. A kick is where the drums' low end (below 120 Hz) jumps up, a clap or snare where 2 to 9 kHz does. If both are equally loud up there, the ring tells them apart: 0.1 to 0.2 seconds after the hit a snare still sounds between 200 and 1000 Hz. A splitter can swallow a hit: if one is missing in a steady row, look for it in the song itself.
3. A transcription says which words are sung and roughly when. It can be more than half a second early, and a whole second on the first word after a pause. It mishears words and leaves some out, so go by the real lyrics. The voice file can also have an "oh" or "yeah" in it that is not in the lyrics.
4. A word's vowel starts where the voice jumps up between about 300 and 3000 Hz, close to its transcribed time. After an R, L, W, M or N the first jump is that consonant, and the vowel is the next one, about 0.15 seconds later. Where a drum covers it, take the beat next to it.
5. Round to the nearest frame.

Each line can have:

| Field | What it does |
|---|---|
| `big` | The word that stands big at the end of the camera's flight: the last one unless you name another (`"SKY"`). `false`: none, all words are small. |
| `each` | `true`: every word of the line is a big one of its own. For a countdown (the numbers are huge) or a chant. |
| `mood` | `"dark"` for a quiet verse: thin white words in the dark. Left out: the lit hall. |
| `look` | The light: `steel` (white, the default), `fire`, `gold`, `ice`, `dim`, `red`, `blue`, `green`, `violet`, or any colour as `"#RRGGBB"`. |
| `act` | What the line does, see below. |
| `exit` | How the camera leaves the big word: `hole` (through a letter: the default when one has a hole), `over` its top, or `beside` it. |
| `scale` | The big word's size, 1 as planned. |

| `act` | What happens | For words like |
|---|---|---|
| `tower` | The camera climbs along a tower of the same word. | higher, up, rise |
| `fall` | The word drops from above and lands on its frame. | drop, fall, down |
| `shatter` | The letters fly apart on the next drum hit. | break, pieces, crash |
| `freeze` | The camera stands still while the line is sung, until the next kick. | stop, freeze, wait |
| `sink` | The small words hang lower and lower, and the camera sinks past them to a floor below. | down, low, deep |

`tower`, `fall` and `shatter` happen to the line's big word. A word that should fall or break needs to be that one, so give it a line of its own if it is not the last ("Drop! Here we go" becomes two lines).

Let the look and the act follow what the line says, and leave most lines without an act: two or three in a chorus are enough. For the whole film, `font` sets the big words' font (`"Inter Black"`; `python tools/textizo3d_flight.py fonts` lists the ones that work), `size` the picture (`[1920, 1080]`; `[1080, 1920]` and `[3840, 2160]` work too, but in a project of that size: in a timeline with a size of its own Resolve still gives a Fusion clip the project's size, and a landscape film in a vertical project came out as a strip in the middle), `"hall": false` leaves out the pillars, `"grain": false` the film grain. `world` gives the whole film the look of a picture (6 below).

### 2. Plan, read the report, build

```
python tools/textizo3d_flight.py plan  my-presets/song.json
python tools/textizo3d_flight.py build my-presets/song.json my-presets/song.setting
```

The report names every word, where it stands in the picture on its frame and for how many frames it can be read. For a big word it also says on which kicks the camera comes closer and how it leaves ("through the O", "over it"). The line about the kicks counts what happens on them: the camera comes closer, a word lights up, or the camera is flying to the next line. It names the kicks on which the camera hardly moves; if there are many after the last word, let the film end earlier. The report marks what needs a look:

- **short**: the camera leaves the word before it can be read. Sung very fast that is normal for an "a" or "the". For a word that matters, put it in a line of its own, or give the line `"big": false`.
- **CUT** or **behind ...**: another word is in the way, or it stands outside the picture. Give the big word before it `"exit": "over"`, or a smaller `scale`.
- **not measured in this font**: the tool knows the letters of A to Z with accents, digits and common signs. For others it guesses the width, so look at those words.
- **the camera has only ... frames**: two lines follow each other too fast. Put them into one line, or set `"big": false` on the first.

The other tool's `check` is made for single looks. On a flight it calls four texts too wide for the frame: those are the pillars, and they are meant to be.

### 3. Paste it and look

The Fusion clip must be as long as the film (the report's first number), and the node the tool names (`Title` or `Grain`) goes into MediaOut1. By hand: paste the file on the Fusion page. With scripts, make the clip first and put the song under it afterwards:

```python
timeline.SetMarkInOut(0, frames - 1)                 # the new clip gets this length
clip = timeline.InsertFusionCompositionIntoTimeline()
timeline.ClearMarkInOut()

pool = project.GetMediaPool()
song = pool.ImportMedia([song_path])[0]
pool.AppendToTimeline([{"mediaPoolItem": song, "mediaType": 2, "trackIndex": 1,    # 2: only sound
                        "startFrame": start, "endFrame": end,                      # the same two numbers as in the .json
                        "recordFrame": clip.GetStart()}])
```

Cut the song in like this whenever `start` is not 0: laid under the film from its beginning, it would be late by `start` frames.

Move the playhead onto the new clip, because the Fusion page opens the clip under it, and paste with the lines in section 20. Resolve doesn't answer while it pastes: about 10 seconds for the song above, 25 seconds for half a minute of fast singing. To replace an older flight, use a new clip, or delete all nodes but MediaOut1 first.

Now look at real frames: every big word 3 frames after its own, and a few frames of two fly-throughs. From Resolve 21.2 a script gets them all in one picture within seconds:

```python
timeline.ExportThumbnails([{"frameOffset": f, "label": str(f)} for f in (198, 218, 238, 282, 372, 470)], {"outputType": "file", "filePath": path, "maxDimension": 1920})
```

`frameOffset` counts from the timeline's first frame. For a film that begins there, it is the song's frame minus `start`.

Rendering takes about a second a frame, so about 20 minutes for half a minute of film: fast moves are drawn up to 40 times for smooth motion blur. `"blur_samples": 16` is quicker for a test. With a script:

```python
resolve.OpenPage("edit")                             # on the Fusion page Quick Export refuses
project.RenderWithQuickExport("H.264 Master", {"TargetDir": folder, "CustomName": "song"})    # writes song.mov
project.GetRenderWithQuickExportStatus()             # finished when its JobStatus is "Render Complete"
```

The second line only starts the render, which then runs on by itself. Ask for the status again every few minutes, in a new call each time: one call of Resolve's MCP server can't last longer than 600 seconds. To render only a few seconds of the film, mark them first with `timeline.SetMarkInOut(first, last)`. Leave `AddRenderJob()` alone: Resolve's own guide for scripts warns that it can crash Resolve.

### 4. Change it

- **By words:** change the line in the `.json`, build again and paste into a new clip. What was changed by hand in the old clip is lost with it.
- **Only a colour or a light:** build into a second file, compare it with the first, and set only the values that differ on the nodes that are already in the timeline (keys with `SetKeyFrames`, as in section 20). That takes a second, not half a minute, and keeps the changes made by hand. A word's colour is on three nodes: the word, its `_mirror` and its `_floor`.
- **By hand:** all camera keyframes are on the node `CAMERA`: `X`, `Y`, `Z` (the point it looks at), `Orbit`, `Tilt`, `Distance` and `Focus` (what is sharp). Every word follows. `HALL_LIGHTS` has the hall's light and its colour; the hall keeps a big word's colour until the next big word. Each word is one node with its name in capital letters; its light is on its Key, Fill and Environment.

### 5. A whole song

Build a song that is much longer than half a minute in parts. The time to paste grows a lot faster than the film: half a minute (340 nodes) takes about 25 seconds, but a song of 200 seconds in one piece (1,900 nodes) 9 minutes. A small part is also quicker to change.

1. Keep the whole song in one `.json`. For each part, change only `start` and `end` and build it into its own file (`song-1.setting`, `song-2.setting`). The tool takes the lines, kicks and claps between the two and leaves out the rest. Only the first part has the title. All frames stay the song's, in the file and in the report.
2. A part ends where the next one starts. Put that frame between two lines: a few frames before the first word of the next one, and at least 0.4 seconds after the last word of this one, better a whole second. Every part begins and ends in the dark, so the cut doesn't show. The best place is a pause, or just before a chorus.
3. Make all the clips first, one after the other. A part from 480 to 954 gets `timeline.SetMarkInOut(480, 953)`; if the first part doesn't start at 0, take its `start` off both numbers. Put the song under them at the end, in one piece: from the first part's `start` to the last part's `end`, with `recordFrame` at the first clip.
4. Paste each part into its own clip, with the playhead on that clip.

### 6. Another look (from a picture)

When the person wants the film to look like a picture (plaster letters on a wall, plastic on a white floor, black paper, gold), add the field `"world"` next to `"title"`. The words, their frames and the camera's flight stay the same. The room, the letters and the light become the picture's, with real shadows:

```json
"font": "Inter Black",
"world": {"background": "#D09E74", "letters": "#EEE6DA", "material": "matte", "light": "warm hard left", "ground": "wall"}
```

| Key | What it says | Left out |
|---|---|---|
| `background` | The room's colour. Two colours, `["#3E8FD8", "#F2F3F5"]`, are a wall and a floor. | It is needed. |
| `letters` | The colour of the letters' fronts. | It is needed. |
| `sides` | The colour of their sides where the light falls on them, if it is another one. The tool shades them by itself. | Like the fronts. |
| `material` | `matte` (plaster, paper, clay), `glossy` (plastic, lacquer) or `metal` (gold, chrome). | `matte` |
| `light` | One word or more: `warm` or `cool`; `hard` (sharp) or `soft` (blurred) shadows; the side the light comes from, `left` or `right`. | White, in between, from the left. |
| `ground` | Where the shadows fall: on a `wall` close behind the words, on the `floor` they stand on, or on a floor that also mirrors them (`mirror`). `none`: no shadows. | `wall` |
| `waiting` | The colour of a word before it is sung. | The background's (with two, the wall's): it waits like a relief in the wall. |
| `pillars` | `true` or a colour: the hall's two rows of pillars. | None. |

1. **Read the picture:** material, background, where the light comes from, how hard the shadows are and what they fall on, what kind of font. Measure the colours instead of guessing them, in the middle of a big letter's front and on the plain background, away from shadows and highlights (`Image.open(path).convert("RGB").getpixel((x, y))` if Pillow is installed). In a picture without letters, take the main colour for the background and the strongest other one for the letters.
2. **Write the field** and choose the nearest `font`. Leave `look` off the lines: here it only paints that line's big word in another colour. `mood`, `act`, `big` and the rest work as before. The title is drawn in the picture's letters too, always with Textizo3D.
3. **Build, paste and compare** real frames with the picture: background, letters, sides, the shadows' direction and edges, the weight of the font. Correct the field and look again. Two rounds are normal.
4. **Can everything be read?** If the small words are too thin for the background, give `"small_font"` the same name as `"font"`. When a sung word hardly differs from a waiting one, the report says so: make one of the two colours darker or lighter, even if the picture has it otherwise.

In such a film, the parts of a long song begin and end in an empty room instead of the dark. A word has no `_floor` node, and a `_mirror` only with `"ground": "mirror"`. Its colour is on curves that go from the waiting colour to its own (`RED_FaceRed`, `RED_SideRed` and so on), so for another colour change the field and build again. `HALL_LIGHTS` is there only with pillars. Leave the nodes that end in `_shadow` alone.

Neon, glass, wood and other textures, smoke or a photo behind the letters have no key. Build the nearest look with the field first, then set the material on the words' nodes yourself (sections 1 to 19), and on the nodes that end in `_mirror`. Tell the person what the film doesn't have from their picture.

### How it is made (for a flight of your own)

- **The space:** Textizo3D's camera looks at the point (0, `T3CamTargetY`, 0). To let it fly, keep the camera's place on a Transform named `CAMERA` that is connected to nothing, with your own number controls, and move every word against it: `PositionX = 3-CAMERA.X`, `PositionY = 0.6-CAMERA.Y`, `PositionZ = -16-CAMERA.Z`, and `T3CamOrbit = CAMERA.Orbit`, `T3CamTilt = CAMERA.Tilt`, `T3CamDistance = CAMERA.Distance`. 3, 0.6 and -16 are then the word's place in the world. `FitToFrame` 0, `T3CamFov` 42.
- **Landing on the beat:** a camera key on the word's frame and one when it leaves, soft in between. A flight of 16 units in about 14 frames feels fast and still clear. Never stop between two words.
- **The metal:** `T3Metal` 1, `T3Roughness` 0.5, `T3Coat` 0, `T3Smudges` 0, a dark environment, no bloom. The fill light gives one big soft reflection: move `T3FillAngle` slowly and it runs across the letters. The key light stands behind the word (`T3KeyAngle` 140 or -140) and only draws the edges and the floor.
- **Light on the beat:** keys on `T3FillIntensity`, `T3EnvIntensity` and `T3KeyIntensity`: 12% two frames before the word, 118% on its frame, 100% twelve frames later.
- **The floor:** a second copy of the word upside down below the floor (`RotationX` 180, `PositionY` mirrored), added with a Merge whose Gain is 0 and Blend 0.36, softened with a Defocus. When the word's letters fly apart, fade this copy out within a few frames: a letter that falls through the floor would come up above it. The word's light on the floor is a third copy with only the key light, `T3FloorMode` 2 and `T3FloorGap` 0.
- **Names:** the copies read the word's lights through expressions (`ROAD.T3FillIntensity`). An expression can't read a node called `Text`, `Number`, `Point`, `Image` or `Gradient`: the control stays at its default, and nothing tells you. Fusion also takes `Road` and `ROAD` for the same name, and a node called `in`, `for`, `end` or another word of the Lua language makes the whole file unreadable. So name nodes in capital letters, and use every name once.
- **Focus:** a Defocus after each word whose size follows its distance from the camera's focus.
- **Speed:** give every node an `EnabledRegion` for the frames it can be seen, except the background.
