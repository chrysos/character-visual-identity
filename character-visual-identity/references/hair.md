# Hair review

Before generation inspect at least two independent real photographs. Record their actual crops and hashes in selection.capilar, relative to the selection and review directory. Keep these files together. Use photographs for hair alone. Do not transfer likeness or lighting. Check the sources visually for duplicates, dye and colored stage lights.

    {"modo":"visual","fotos":[{"arquivo":"a.jpg","sha256":"…","origem":"source A","caixa":[x,y,width,height]},{"arquivo":"b.jpg","sha256":"…","origem":"source B","caixa":[x,y,width,height]}]}

Inspect every view at native scale alongside its approved counterpart. In review.capilar key each view by its exact name. Record caixa inside the hair and the following five pairs plus the three texture checks below [status, observation] using conforme or rever. Check raiz (growth direction and transition at the headband), mechas (unequal strand groups with gaps), pontas (taper, gravity and repeated hooks), volume (side profile, fringe and nape across views) and cor (roots, highlights and continuity with the body). For black hair look for opaque fringe blocks and painted shine. For tiny views report limits and compare the silhouette against the portrait. If uncertain, stop. Use visual for all colors except a natural blond target in comparable neutral light.

For modo "loiro natural" the script also flags median red minus green more than 10 levels above the warmest source in 8-bit RGB. Use an interior midtone patch with at least 30 warm pixels (105 < R < 249, R > G > B, R minus B > 18). Experimental warning threshold, not a physical model. Review lighting before a new attempt. Never change samples to force a pass. Geometry and wig judgments require real visual inspection. For a standalone audit run python3 scripts/capilar.py audit.json with planoCapilar, imagem, sha256, vistas and capilar. Retain the original approvals separately.

## Repeated texture and strand direction

Before generation, freeze comparable interior regions at the same anatomical location on real references and on the approved sheet. Avoid the forehead, plate, fabric and background. Match scale, focus and light. A color match alone cannot approve a new haircut. Check roots, fringe, crown and nape at native scale and glance at the silhouette at display size. Preserve the identity and cut. Avoid copying a single curl or spike around the head. Direction should follow local growth, gravity and compression by the headband. Do not request random noise as a substitute for variation.

In addition to the original five pairs, each view requires three separate observations in the same format. Use the actual location and explain any uncertainty. A repeated set of observations blocks review.

- repeticao — compare distant areas for duplicated tufts, rows of hooks or parallel bands of highlights.
- orientacao — follow changes of direction from the crown to the temples and fringe. A straight fringe can be coherent.
- intervalos — compare widths, gaps and contrast between tufts. Note changes across adjacent angles. Check that softness has not turned the whole head into a uniform fuzzy surface.

The report includes descriptive measurements. A central 2:1 luminance crop is downsampled to 64 × 32 without enlargement and split into 32 tiles. Repetition is the median best cosine match of non-neighboring high-pass tiles. Values at or above 0.90 trigger review for near copies. Local gradient tensors yield axial direction in degrees from horizontal and alignment from zero to one. Interval variation is the coefficient of variation of distances between smoothed brightness peaks on scan lines. Contrast variation is the coefficient of variation of local high-pass RMS. These are proxies for visible patterns, not actual counts or diameters of hairs.

For neutral blond only, at least three measurable views and two measurable photos trigger a review if median contrast variation falls below every reference. This exploratory rule comes from a small sample. Check exposure, motion blur, hair type and crop placement before interpreting. It must not be applied to black hair. No universal direction or spacing threshold is supported. Missing measurements appear as null. When any candidate value is unavailable, include a per-view limite describing the resolution issue and comparison to the corresponding portrait. Do not claim strand detail from full-length images. Re-review missing or uncertain evidence before proceeding.
