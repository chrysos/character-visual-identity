# Character Visual Identity

A Codex skill for keeping a character recognizable across portraits, full-body studies, and scenes. It helps you compare sources, document artistic choices, and check each new image against an approved reference.

**Experimental preview.** Image generation requires an image tool in your environment. The local scripts check measurements and review records. A person makes the final visual judgment.

## 01 · Barack Obama, December 2012

**How do you preserve a face when the expression changes?** A smile changes the shape of the mouth and how full the cheeks appear. For this study, we used three photographs to answer different questions.

**Example request**

> Use $character-visual-identity to reconstruct Barack Obama’s appearance in December 2012. Create a five-view portrait sheet and a matching full-body sheet. Keep his expression neutral, preserve natural asymmetries, and use the same soft studio lighting throughout.

### Facial reference

![AI-generated portraits of Barack Obama in December 2012, from left profile through front to right profile](examples/obama-2012-face-v2.png)

*From left to right, the views show his left profile, left three-quarter view, front, right three-quarter view, and right profile. The two left-side views extend the [earlier three-view study](examples/obama-2012.png).*

| Photographic reference | What it tells us |
| --- | --- |
| [Front portrait](https://commons.wikimedia.org/wiki/File:President_Barack_Obama.jpg) | Face width, hairline, and ear placement. |
| [Oval Office photograph](https://commons.wikimedia.org/wiki/File:Barack_Obama_in_the_Oval_Office.jpg) | Eyelid opening and lip shape at rest. A hand obscures part of the jaw. |
| [Side view](https://commons.wikimedia.org/wiki/File:Barack_Obama_profile.jpg) | Nose and chin contours. The head tilt limits the precision of the reconstructed profile. |

**Why we kept the frontal outline.** We marked 66 landmarks on each of the first two photographs. When we aligned them using eye-to-mouth distance, the second face appeared narrower. When we used the distance between the pupils, it appeared wider. We kept the outline from the frontal portrait and used the second photograph to guide the resting expression.

### Full-body reference

![AI-generated full-length views of Barack Obama in a navy suit, white shirt and blue tie, in the same five poses](examples/obama-2012-body-v2.png)

The [standing photograph at the Pentagon](https://commons.wikimedia.org/wiki/File:President_Barack_Obama_and_Secretary_of_Defense_Leon_E._Panetta_observe_a_moment_of_silence_at_the_Pentagon_Memorial_Sept_120911-D-NI589-408.jpg) helped establish shoulder slope and posture. A [rear view while walking](https://commons.wikimedia.org/wiki/File:P102812PS-0145_%288227356695%29.jpg) helped estimate leg proportions. We used 1.85 m as a working height. The suit is illustrative.

**What we checked.** Both sheets are AI-generated reconstructions. We compared five facial landmarks across the three angles shared with the earlier portrait and then checked all five full-body views against the new facial sheet. We reviewed lighting and overall pose visually because the earlier sheets had only three views. Use the close-ups to judge details such as iris color and skin texture.

## 02 · Nicholas II, 1896

How much of a face can we recover from a photograph taken in 1896? We used three historical photographs to guide the reconstruction. The two frontal views let us compare 33 landmarks per photograph. The family portrait provided a separate check at an angle.

### Historical photographs

| [N05 · Nicholas II with the Duke of Connaught](https://commons.wikimedia.org/wiki/File%3ATsar_Nicholas_II_and_the_Duke_Arthur_of_Connaught.jpg) | [N03 · Standing portrait without headgear](https://commons.wikimedia.org/wiki/File%3ANicholas_II%2C_Emperor_of_Russia.jpg) | [N04 · Nicholas II with Alexandra and Olga](https://commons.wikimedia.org/wiki/File%3A1896._%D0%9D%D0%B8%D0%BA%D0%BE%D0%BB%D0%B0%D0%B9_II_%D1%81_%D0%90%D0%BB%D0%B5%D0%BA%D1%81%D0%B0%D0%BD%D0%B4%D1%80%D0%BE%D0%B9_%D0%A4%D0%B5%D0%B4%D0%BE%D1%80%D0%BE%D0%B2%D0%BD%D0%BE%D0%B9_%D0%B8_%D0%B4%D0%BE%D1%87%D0%B5%D1%80%D1%8C%D1%8E_%D0%9E%D0%BB%D1%8C%D0%B3%D0%BE%D0%B9.jpg) |
| --- | --- | --- |
| [![Nicholas II with the Duke of Connaught](examples/nicholas-ii/N05.jpg)](https://commons.wikimedia.org/wiki/File%3ATsar_Nicholas_II_and_the_Duke_Arthur_of_Connaught.jpg) | [![Standing portrait without headgear](examples/nicholas-ii/N03.jpg)](https://commons.wikimedia.org/wiki/File%3ANicholas_II%2C_Emperor_of_Russia.jpg) | [![Nicholas II with Alexandra and Olga](examples/nicholas-ii/N04.jpg)](https://commons.wikimedia.org/wiki/File%3A1896._%D0%9D%D0%B8%D0%BA%D0%BE%D0%BB%D0%B0%D0%B9_II_%D1%81_%D0%90%D0%BB%D0%B5%D0%BA%D1%81%D0%B0%D0%BD%D0%B4%D1%80%D0%BE%D0%B9_%D0%A4%D0%B5%D0%B4%D0%BE%D1%80%D0%BE%D0%B2%D0%BD%D0%BE%D0%B9_%D0%B8_%D0%B4%D0%BE%D1%87%D0%B5%D1%80%D1%8C%D1%8E_%D0%9E%D0%BB%D1%8C%D0%B3%D0%BE%D0%B9.jpg) |
| Nicholas is on the left. This was the clearest view of his hairline, eyebrows, moustache and beard. | The frontal pose helped check face width, the slope of the shoulders and the proportions of the standing figure. | The slight turn shows how the ear sits relative to the temple and how the moustache meets the beard. |
| Robert Milne, 1896 · Royal Collection, RCIN 2160257 | Unknown photographer, 1896 · Royal Collection, RCIN 2926933 | Sergey Levitsky, circa 1896 |

*Click a photograph for its source record and rights information on Wikimedia Commons.*

### Facial reconstruction

![AI-generated five-view study of Nicholas II at age 28](examples/nicholas-ii/face.png)

Neither side was photographed in full profile in these three sources. Both profiles are reconstructions. The beard hides the chin, and the high collars limit what we can infer about the neck.

### Full-body reconstruction

![AI-generated five-view full-body study of Nicholas II in neutral clothing](examples/nicholas-ii/body.png)

The plain shirt and trousers make the silhouette easier to compare across views. They are a study outfit, not a reconstruction of a particular uniform.

## 03 · Cleopatra VII, 40–35 BCE

How do you reconstruct a face when two ancient portraits disagree? We used the marble for frontal proportions and the coin for the profile. Both AI studies show one possible interpretation of the queen in her early thirties.

### Historical references

| [C1 · Berlin marble](https://commons.wikimedia.org/wiki/File:Kleopatrab%C3%BCste_Altes_Museum_Berlin.jpg) | [C2 · Antioch tetradrachm, c. 36 BCE](https://commons.wikimedia.org/wiki/File:Cleopatra_Tetradrachm_Antiochia.jpg) |
| --- | --- |
| ![Marble head attributed to Cleopatra VII](examples/cleopatra-vii/C1.jpg) | ![Cleopatra on the left and Antony on the right](examples/cleopatra-vii/C2.jpg) |
| The oval face narrows toward the chin. The attribution is uncertain. | The left portrait informed the arched nose, prominent chin, waves and diadem. Engraving may exaggerate these features. |
| Author unlisted, uploaded by Didi46 · [CC BY 2.5](https://creativecommons.org/licenses/by/2.5/) | Otto Nickl · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

See the [Historical Museum in Oslo](https://www.historiskmuseum.no/english/exhibitions/good-as-gold/cleopatra/index.html) for a comparison of the portraits.

### Facial reconstruction

![AI reconstruction of Cleopatra VII in five views](examples/cleopatra-vii/face.png)

Brown eyes, dark hair and [skin tone](https://www.livescience.com/archaeology/ancient-egyptians/what-did-cleopatra-egypts-last-pharaoh-really-look-like) are artistic choices. Small skin marks vary across views. Two modern photographs informed texture only ([A](https://commons.wikimedia.org/wiki/File:NataliePortmanTIFFSept10.jpg), [B](https://commons.wikimedia.org/wiki/File:Gal_Gadot_by_Gage_Skidmore.jpg)).

### Full-body reconstruction

![Five full-length AI views in a linen study costume](examples/cleopatra-vii/body.png)

The facial sheet guided all five poses. The nominal 160 cm height and average build are drawing conventions. The linen chiton and sandals illustrate a Hellenistic-inspired outfit. The belt knot shifts slightly between views.

## 04 · Naruto Uzumaki, age 17

This AI interpretation shows Naruto at rest in his standard Shippuden outfit during the Fourth Shinobi World War. The three-view studies established his likeness. Two new angles reveal his left side.

### Visual references

| Source | What it informed |
| --- | --- |
| [Manga retrospective](https://naruto-official.com/en/news/01_1611) | Age and story context, hair silhouette and cheek markings. |
| [Anime front](https://naruto-official.com/en/anime/naruto2/list/01_445), [rear](https://naruto-official.com/en/anime/naruto2/list/01_446) and [series artwork](https://naruto-official.com/en/anime/naruto2) | Recurring jacket colors, headband ties and sleeve placement. The early episodes only informed the outfit. |
| [Tamashii Nations](https://tamashiiweb.com/item/13853/?wovn=en) and [Naruto Official](https://naruto-official.com/en/news/01_2732) | Two views of the same figure line helped locate the thigh strap, pouch and sandals. We treated them as one source family. |

### Hair references

[Julian Brandt](https://commons.wikimedia.org/wiki/File:Julian_Brandt_Germany_Austria_June_2018.jpg) and a [side profile](https://commons.wikimedia.org/wiki/File:Teen_blonde_hair.jpg) informed the blond color, strand direction and spacing. The revised hair was layered over the approved studies to preserve the face and clothes. In the fourth view the strands still look more parallel than in the other angles.

### Facial study

![Five photographic interpretations of Naruto with the Leaf forehead protector](examples/naruto-uzumaki/face.png)

The blue eyes are slightly lighter than in the approved three-view portrait. The three marks on each cheek vary in contrast as the head turns.

### Full-body study

![Five full-length views of Naruto in the orange and black Shippuden outfit](examples/naruto-uzumaki/body.png)

The first attempt lost the thigh wrap in the front view. This revision keeps the spiral on the left sleeve and the holster on the right thigh. The near leg hides most of the wrap in the left profile. We used 166 cm as a working height.

These unofficial fan studies are independent of the rights holders. The original artwork is linked above.

## 05 · Sasuke Uchiha, age 17

This AI study depicts Sasuke at the Team 7 reunion during the Fourth Shinobi World War. He has a neutral expression and dark eyes with the Sharingan inactive. The earlier portrait covered three angles. The two left-side views are inferred.

### Visual references

| Source | What it informed |
| --- | --- |
| [Manga retrospective](https://naruto-official.com/en/news/01_1858) | The story period, fringe and expression at rest. |
| [Anime stills](https://naruto-official.com/en/news/01_1342) and [Team 7 reunion](https://naruto-official.com/en/anime/naruto2/list/01_817) | The closed collar, short sleeves and layers at the waist. |
| [Tamashii Nations](https://tamashiiweb.com/item/13854/?wovn=en) and [Grandista](https://naruto-official.com/en/news/01_1839) | The rope, leg coverings and sandals. The shirt differs between versions, so the anime guided the collar. |
| [Grand Prix Final](https://commons.wikimedia.org/wiki/File:2014_Grand_Prix_Final_-_Yuzuru_Hanyu_SP.jpg) and [Sochi](https://commons.wikimedia.org/wiki/File:Yuzuru_Hanyu-Sochi_2014.jpg) | Two photographs of Yuzuru Hanyu helped assess the direction and volume of black hair. |

### Facial study

![Five photographic interpretations of Sasuke with a closed gray collar](examples/sasuke-uchiha/face.png)

The review followed the part at the crown, the gaps in the fringe and the taper at the nape. Some loose strands still arc above the crown. The black hair review combined texture measurements with visual inspection.

### Full-body study

![Five full-length views of Sasuke with a purple rope belt and sheathed sword](examples/sasuke-uchiha/body.png)

The portrait guided the full-body sheet. Both profiles show how the sheath sits behind the belt. The rope ends overlap differently as the figure turns. At this scale, the hair silhouette is visible but individual strands are too small to assess.

These unofficial fan studies are independent of the rights holders.

## 06 · Character continuity in action

![Naruto charges with a Rasengan on the left as Sasuke reaches forward with Chidori on the right, beneath the statues at the Valley of the End.](examples/scenes/valley-of-the-end-v1.png)

For this AI-generated fan scene, the skill used both characters’ five-view portraits and full-body studies as references. The camera drops to water level, the wind sweeps their hair back, and both faces turn toward each other.

Compare the profiles with the studio portraits. On the left, look for [Naruto’s](examples/naruto-uzumaki/face.png) blue eye, three cheek marks and swept blond fringe. On the right, follow [Sasuke’s](examples/sasuke-uchiha/face.png) jawline and the strands of black hair framing his cheek.

The scene also shows why costume details need a separate check. Naruto’s spiral patch appears on his right sleeve here. His [full-body reference](examples/naruto-uzumaki/body.png) places it on the left.

## Install

You’ll need Git, Python 3, and ImageMagick 7. Run these commands in a Bash-compatible shell.

```sh
git clone https://github.com/chrysos/character-visual-identity.git character-visual-identity-repo
cd character-visual-identity-repo
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r character-visual-identity/requirements.txt
magick -version
(cd character-visual-identity && python -I -B -m unittest discover -s tests -v)
```

After the tests pass, install the skill. These commands stop short of overwriting an existing installation.

```sh
dest="${CODEX_HOME:-$HOME/.codex}/skills/character-visual-identity"
mkdir -p "$(dirname "$dest")"
mkdir "$dest" && cp -R character-visual-identity/. "$dest/"
```

Start a new Codex session with the virtual environment active. Invoke `$character-visual-identity` and describe the subject, time period, and intended use. You can work in your preferred language.

**Upgrading from the Portuguese name?** Back up any local changes and move the old `identidade-visual-personagem` folder outside the skills directory before installing. Existing project files keep their original JSON keys and values.

## Workflow

1. **Research the subject.** Separate documented traits from estimates and creative choices. Check clothing and accessories against independent sources.
2. **Approve a reference sheet.** Record the time period, facial structure, coloring, and lighting. Capture the front, both three-quarter views, and both profiles. Add a back view for complete outfits.
3. **Generate a candidate.** Check the selected references before generation. Save each attempt separately.
4. **Review the result.** Compare landmarks, lighting, and texture. For local edits, check that every pixel outside the approved area stayed unchanged.

## Automatic mode

> Use $character-visual-identity in automatic mode. Research the subject, generate five portrait views and a matching full-body sheet, and bring both back for editorial review.

The agent handles research, generation, and visual inspection. The [local runner](character-visual-identity/references/automatic.md) checks each selection, pins inputs, and rechecks the portrait before the body step. Missing waivers, changed files, or failed inspections stop the run. The portrait stays provisional until you approve it.

From the repository root, resume an existing attempt with `python -B character-visual-identity/scripts/automatico.py project/attempt-01`. This command reports the next action. It does not invoke a generator or approve an image.

## Hair review

The [hair review guide](character-visual-identity/references/hair.md) explains how to record reference photos and inspect each angle. The checks flag repeated textures and report strand direction, spacing and local contrast. The experimental blond contrast rule does not apply to black hair. Small full-body crops still require visual comparison with the portrait.

## Run the checks

Copy the [selection template](character-visual-identity/references/selecao-modelo.json) and [review template](character-visual-identity/references/revisao-modelo.json) into a private project folder. Fill in the file paths, coordinates, hashes, and review notes. The detailed guides and validator messages are in Portuguese. Keep JSON keys and controlled values unchanged.

From the repository root, run the first command before generation and the second after completing the review.

```sh
python character-visual-identity/scripts/prevenir.py project/selection.json
python character-visual-identity/scripts/regressao.py project/review.json
```

Open the HTML report next to the review file. Inspect the crops and written assessments before confirming. The confirmation code is tied to the version reviewed.

## Limitations and privacy

- The scripts rely on the landmarks and labels you supply. They do not perform facial recognition. Review free poses visually and check each character separately in group scenes.
- Compression and combined transformations can defeat duplicate detection.
- Use trusted local files that you have permission to use. Reports can embed portraits and source images. Keep them out of public repositories.

[Skill guide](character-visual-identity/SKILL.md) · [Facial mapping](character-visual-identity/scripts/mapa/guia.md) · [Tests](character-visual-identity/TESTES.md) · [Review integrity](character-visual-identity/references/integridade.md)

## License

The [MIT License](LICENSE) covers the code, instructions, and written documentation. Images in `examples/` are excluded.
