# assets

Two things live here and they have different rules.

**`prompts/`** is the prompt library. It is not published; it records what each
drawing asset must contain and the facts it must survive. Read
`prompts/SPECS.md` before running anything.

**Published assets** live under `deploy/public/assets/` because the Netlify
publish root is `deploy/public`. Do not put runtime images at repo root.

## Standing rule

Generation cannot hold a bar count, a spacing or a dimension string. Generate
the sheet appearance, then overwrite the numbers in a drafting pass. A sheet
with wrong numbers is worse than a bare schematic.

Every asset that carries linework must also carry the banner
`NOT FOR CONSTRUCTION — PRELIMINARY REVIEW BUILD` until item 30 and the
independent review close.

## Naming

    deploy/public/assets/<group>/<subject>[-variant].<ext>

Groups: `hero`, `drawings`, `social`, `ui`. Lowercase, hyphenated, no spaces,
no version numbers. Superseded files are deleted, not suffixed.

## Linework on light surfaces

Do not chase alpha for line drawings. Flatten to pure white and apply
`mix-blend-mode: multiply`; the linework drops onto the surface with no matte
halo. Alpha is reserved for photographic cut-outs with real tonal edges.
See `ui/blend.css`.

## Not in this set

Photographic hero renders are mood only. Any figure shown in a render is
illustrative and must not be read as a dimension.
