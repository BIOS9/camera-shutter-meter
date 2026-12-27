# Searching for parts

`tools/parts.py` searches a downloaded copy of the JLCPCB/LCSC catalogue by
electrical values. Start a shell with the tools first:

    nix develop

Download the catalogue once (about 0.5 GB, 4.1 GB unpacked):

    tools/parts.py --fetch

Then search for an `adc`, `opamp` or `photodiode`:

    tools/parts.py opamp 'ch=4' 'gbw>=10M' 'ib<=10p' 'stock>=50' --sort price

`tools/parts.py opamp --fields` lists what you can filter on, and `--help`
explains the filters. A part with an unknown value is dropped, and the number
dropped is shown. Distributors make mistakes, so check the datasheet.

## DigiKey and Mouser

`tools/digikey.py` and `tools/mouser.py` are small Python modules for the
suppliers' own search services. They read your API keys from
`~/.config/camera-shutter-meter/`:

- `digikey_client_id.txt` and `digikey_client_secret.txt`
- `mouser_api_key.txt`

Keep keys out of this directory.

## Problems

| Message | Solution |
|---|---|
| `no catalogue: run tools/parts.py --fetch` | download the catalogue as above |
| `unknown field` | the message lists the valid names |
