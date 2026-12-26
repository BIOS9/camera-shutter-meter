# Part selection

Searched 2026-12-26 with `tools/parts.py` against the JLCPCB/LCSC catalogue of
2026-12-22. Prices are US$ each at 10 off, from that catalogue. DigiKey, Mouser
and element14 have not been searched yet. Distributor parameters contain
mistakes, so a pick is only final once its datasheet has been checked.

## ADC: 2 x ADS7953 (TSSOP-38)

    tools/parts.py adc 'bits>=12' 'ch>=11' 'rate>=1M' 'vmin<=5' 'stock>0' --sort rate:desc
    tools/parts.py adc 'bits>=12' 'ch=8' 'rate>=180k' 'stock>=5' 'price<=45'

| Option | Cost | Rate per sensor | Notes |
|---|---|---|---|
| **2 x ADS7953SBDBTR** (C914119) | 10.54 | ~167-200 kS/s | 3.3 V, SPI, leaded; 139 in stock. Automotive ADS7953QDBTRQ1 (C701668): 488 in stock |
| 2 x ADS7951SDBTR (C701665) | 10.66 | ~167-200 kS/s | same family, 8 inputs each; 1708 in stock |
| 2 x ADS8588SIPMR (C575544) | 16.60 | 200 kS/s | 16 bit, all inputs sampled at once; needs 5 V, LQFP-64 |
| 1 x MAX11131AUI+T (C7457799) | 34.31 | ~170 kS/s at 30 MHz SPI | no stock; TQFN version also none |
| 1 x ADS7953 | 5.27 | 91 kS/s | meets the minimum only |

Datasheet still to check: full rate at 3.3 V, reference, input drive.

## Op-amp: 3 x TLV9064IDR (SOIC-14)

    tools/parts.py opamp 'ch=4' 'gbw>=10M' 'gbw<=100M' 'ib<=10p' 'vmin<=3.3' 'vmax>=3.3' 'vmax<=6' 'rr~out' 'pkg~SO' 'stock>=50'

C388176, 0.36, 7034 in stock. 10 MHz, 0.5 pA, 0.3 mV offset. Of 67 matches,
cheaper ones mostly have several mV of offset; faster ones add nothing here,
because the aperture limits edge speed. Second source: TP2414-SR (C248721).

## Photodiode: SFH 2704

    tools/parts.py photodiode 'wlo<=600' 'pkg!~插件|TO-|DIP|Through|P=' 'stock>=20'

C2833005, 0.63, 106 in stock. The catalogue has no active area or capacitance,
so this search cannot rank photodiodes properly; repeat it on DigiKey. SFH 2704
does meet every requirement according to its own datasheet. Alternatives:
SFH 2704A (C26710477, area not checked), VEMD8080 (C511402, 4.6 mm^2).

## Controller

Not searched yet. Teensy 4.1 is the working choice.
