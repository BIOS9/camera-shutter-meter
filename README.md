# Camera shutter meter

Measures the shutters of film cameras during repair: exposure time at several
points in the frame, curtain travel, evenness, tilt, bounce and flash sync.

A sensor board sits at the film plane, a steady light shines through the open
lens mount, and light at each sensor is digitised and streamed to a PC.

- [docs/requirements.md](docs/requirements.md): what each part must do, and why
- [docs/design.md](docs/design.md): the current design and open questions
- [docs/parts.md](docs/parts.md): part search results and picks
- `tools/parts.py`: offline parametric search; run `--fetch` once first
- `tools/digikey.py`: DigiKey API client; needs `digikey_client_id.txt` and
  `digikey_client_secret.txt` in the repository root (git-ignored)
- `tools/mouser.py`: Mouser API client; needs `mouser_api_key.txt`, likewise

Status: choosing parts. Nothing has been built or ordered from this repository.
