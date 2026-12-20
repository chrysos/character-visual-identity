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

## Install

You’ll need Git, Python 3, and ImageMagick 7. Run these commands in a Bash-compatible shell.

```sh
git clone https://github.com/chrysos/identidade-visual-personagem.git character-visual-identity-repo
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
