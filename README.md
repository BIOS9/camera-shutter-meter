# Camera shutter meter

Measures the shutters of film cameras during repair: exposure time at several
points in the frame, curtain travel, evenness, tilt, bounce and flash sync.

A sensor board sits at the film plane, a steady light shines through the open
lens mount, and light at each sensor is digitised and streamed to a PC.

- [docs/requirements.md](docs/requirements.md): what each part must do, and why
- [docs/design.md](docs/design.md): the current design and open questions
- [docs/parts.md](docs/parts.md): part search results and picks
- [docs/budget.md](docs/budget.md): cheaper version, with parts list and alternatives
- `tools/parts.py`: offline parametric search; run `--fetch` once first
- `tools/digikey.py`, `tools/mouser.py`: supplier API clients

API keys live outside the repository, in `~/.config/camera-shutter-meter/`
(`digikey_client_id.txt`, `digikey_client_secret.txt`, `mouser_api_key.txt`).
Never put them in this directory.

Status: choosing parts. Nothing has been built or ordered from this repository.
