# Fermentation handoff · December 13, 2026

## Six-lesson navigation · December 14, 2026

[Production](https://dr-garcia-fermentation.netlify.app/) · [GitHub](https://github.com/victogarcia4/dr-garcia-fermentation) · [Release snapshot](https://6b2028cf6f29637029d6df2e--dr-garcia-fermentation.netlify.app/)

[Chapter 4 Metabolism](https://dr-garcia-chapter-4.netlify.app/) lists five lessons including [DNA Replication](https://dr-garcia-dna-replication.netlify.app/). [Cell Cycle](https://dr-garcia-cell-cycle.netlify.app/) belongs to Chapter 3. Each lesson header links to the other five lessons and the Chapter 4 home. The current page is marked.

The instructor portrait is 30% smaller in both dimensions in the footer (4.9 rem) and closing credits (161 pixels at 1080p). The earlier master and web video are backed up locally under `production/cache/credit-update`. Audio and subtitle stream contents, frame counts and timing were checked against the originals. The current master and upload ZIP stay local. The repository contains the 720p web video and source.

| Current file | Bytes | SHA-256 |
| --- | ---: | --- |
| `Video/Fermentation.mp4` | 174,535,695 | `941a07afcfb0e8862b37997456c19718c3c81ac327c2484eb01d1faa1b46dd8b` |
| `app/media/fermentation.mp4` | 44,163,435 | `69f06d7e82270f2d4c8e548711c9084319dee5942e9ba552e0142164fdf62d4d` |

The `fermentation-netlify.zip` archive was rebuilt and checked against the app files. Chrome checks covered link targets, keyboard focus, a 320 to 1366 pixel viewport range, 200% text, extra letter spacing and high contrast. Human review of the science, speech, captions, screen reader behavior and physical mobile devices remains open.

## Previous releases

The following records describe earlier versions. Use the file sizes, checksums and navigation above for this release.

## Chapter 4 update · December 14, 2026

[Production](https://dr-garcia-fermentation.netlify.app/) · [Verified deployment](https://6b202261bd352c349b367928--dr-garcia-fermentation.netlify.app/) · [GitHub](https://github.com/victogarcia4/dr-garcia-fermentation)

Share [Chapter 4 Metabolism](https://dr-garcia-chapter-4.netlify.app/) with students. The header now links to the chapter home and the other three lessons, including [DNA versus RNA](https://dr-garcia-dna-versus-rna.netlify.app/). The current lesson is marked. This release changes navigation only. The original animation and activities are unchanged.

The Desktop folder is `Fermentation`. The refreshed local archive is `fermentation-netlify.zip`. The Netlify CLI published the app directory directly. Future Git pushes alone do not update this site. In Chrome, all four outgoing links and the four incoming routes worked by keyboard. Checked layouts at 320, 390, 768 and 1366 CSS pixels with default settings and with 200% text, expanded spacing and high contrast. Physical-device and assistive-technology review remain open.

## Original production notes

## Release

[Production](https://dr-garcia-fermentation.netlify.app/) · [Netlify deployment](https://6b1f41644e04fe548d1396d4--dr-garcia-fermentation.netlify.app/) · [GitHub](https://github.com/victogarcia4/dr-garcia-fermentation)

The new project lives in the Fermentation folder beside Cellular Respiration. The static site in `app` was published directly with the Netlify CLI. The repository uses main. Automatic deployment on push has not been configured. The original respiration repository and site were left unchanged.

| Deliverable | Location | Contents |
| --- | --- | --- |
| Local master | Video/Fermentation.mp4 | 1920 × 1080, 24 fps, 4,196 frames, 174.9 s, H.264, mono AAC, English subtitles, eight lessons plus credits |
| Local alternatives | Video/Fermentation.en.vtt and Video/Fermentation.txt | Timed captions and descriptive transcript |
| Browser media | app/media/fermentation.mp4 | 1280 × 720, fast start, same narration and running time |
| Study site | app/index.html | Self-contained site with caption track, stills, scenarios, references and practice |
| Local upload archive | fermentation-netlify.zip | 27 site files plus a Netlify headers file with index.html at the archive root |

Back up the local Video folder separately. The 174,577,006-byte master, model weights, render cache, ZIP and course originals are excluded from Git. The repository contains the 44,154,608-byte web MP4, all other site files and the generator.

## Science and provenance

The Chapter 4 course outline (§4.4 B–D) supplied the two fermentation branches. Hole’s Human Anatomy & Physiology, 15th ed., Chapter 4 (slides 17–29) informed glycolysis and the comparison to respiration. Chapter 3 and 4 Cells and Metabolism, p. 15, Fig. 3.16, supplied the mitochondrial context. The supplied Google search did not expose a readable results page. The topic was checked directly with the following sources.

- OpenStax Microbiology [8.3 Cellular Respiration](https://openstax.org/books/microbiology/pages/8-3-cellular-respiration) and [8.4 Fermentation](https://openstax.org/books/microbiology/pages/8-4-fermentation) distinguish respiratory chains and organic acceptors. The two net ATP in these examples come from conventional glycolysis. Other microbial pathways can differ.
- [Muscle lactate review](https://pmc.ncbi.nlm.nih.gov/articles/PMC11274880/), [yeast overview](https://www.ncbi.nlm.nih.gov/books/NBK562899/) and [bacterial ethanol example](https://pmc.ncbi.nlm.nih.gov/articles/PMC6260413/) support the organism examples and exceptions. The lesson avoids treating oxygen absence as the only trigger for lactate production or assigning every bacterium one route.
- The film gives about 30–32 ATP for complete aerobic glucose oxidation in a human cell. The course notes use the older 36-ATP estimate. Both conventions are explained in the app. See [mitochondrial energy conversion](https://www.ncbi.nlm.nih.gov/books/NBK26894/) and [shuttle accounting](https://pmc.ncbi.nlm.nih.gov/articles/PMC5409486/).
- ModernGL renders procedural yeast, rods, membrane, mitochondrion and molecular markers. Protein geometry uses Cα coordinates from [1U0F](https://www.rcsb.org/structure/1U0F), [1I0Z](https://www.rcsb.org/structure/1I0Z) and [4W6Z](https://www.rcsb.org/structure/4W6Z). The human lactate dehydrogenase illustrates the reaction class. The bacterial chain is schematic. Sizes, colors, motion, electron transfers and carbon markers are teaching approximations. The animation is a 3D illustration.
- Original campus and portrait files come from the course’s teaching package. The narration is synthetic Kokoro v1.0, US English af_heart, speed 1.02.

## Rebuild and preview

The web app needs no build. To preview by HTTP, install aiohttp and run `python production/preview.py` from the project root. Open [localhost](http://127.0.0.1:4486/).

Re-rendering uses Python 3.12, OpenGL 3.3, the packages in production/requirements.txt, Windows Segoe UI fonts, network access for the initial structure downloads and a KOKORO_DIR environment variable pointing to the folder with kokoro-v1.0.onnx and voices-v1.0.bin. Use these commands from the project root after preserving any earlier exports you wish to keep.

~~~powershell
python -X utf8 production/voice.py
python -X utf8 production/movie.py
python -X utf8 production/movie.py render
python -X utf8 production/package.py
python -X utf8 production/archive.py
~~~

The second command renders preview frames only. For script changes, review cue timing, still extraction points, study.js scene links and descriptions, both text transcripts and the visible duration. Use a fresh cache after changing voice settings. For an authorized release, confirm the linked project is dr-garcia-fermentation before deploying the app directory.

## Verification and remaining review

- Both MP4s decoded through the end using FFmpeg. Inspected representative rendered shots and sampled narration. All 44 VTT cues match the spoken script text, are ordered, do not overlap and fit the timeline. The direct-file fallback uses the 31 spoken sentences.
- Chrome via Playwright passed local and live runs. Checked playback, speed, caption loading, all eight chapter seeks, transcript seek, still listening, six unique pathway pairs, seven explorer selections, three scenario recordings, five questions and reset, shortcut disabling, preferences, storage, reset and reduced motion. Direct file playback passed.
- Document width checks passed at 320, 390, 768, 1024 and 1440 CSS pixels, plus 320, 390, 768 and 1440 at 200% preference size with high contrast and expanded spacing. No page exceptions or HTTP errors occurred in the final browser runs.
- All 27 production responses matched local file SHA-256 hashes. Netlify returned HTTP 206 for a video range request and text/vtt for captions. ZIP integrity and file hashes passed.
- A complete human caption and pronunciation review, faculty review of examples and grading conventions, assistive technology, physical device and cross-browser checks remain open. Accessibility is a design target.

~~~text
A0671737FEE00E0605DBF41450A915C282B3F2B0FC579196815166AD7BC3398D  Video/Fermentation.mp4
2EA83DD9372E75F45EF25A2532A94EC35B96628DFA84F3F8B33CF435E464358C  app/media/fermentation.mp4
~~~
