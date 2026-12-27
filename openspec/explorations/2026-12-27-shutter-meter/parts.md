# Part selection

Searched 2026-12-26 with `tools/parts.py` against the JLCPCB/LCSC catalogue of
2026-12-22. Prices are US$ each at 10 off, from that catalogue. DigiKey was used for
photodiodes; Mouser and element14 have not been searched yet. Distributor parameters contain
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

ADS7953 datasheet check (SLAS605): 1 MS/s at 20 MHz SCLK over the whole
2.7-5.25 V supply range; 325 ns acquisition, 15 pF input. It needs an external
reference of 2-3 V (2.5 V nominal) with a 10 uF ceramic at the pin. With the
multiplexer output tied to the ADC input, source resistance must be 100 ohm or
less for the 0-Vref range (TI also recommends 50 ohm or less), so each op-amp
drives its input directly or through a small resistor.

Found on DigiKey (ADC category, 8 to 32 inputs, in stock):

- AD7266BSUZ (TQFP-32): 12 inputs, two converters sampling simultaneously,
  listed at 2 MS/s with a 2.7-5.25 V supply and an internal 2.5 V reference.
  One chip could replace both ADS7953. 29.69 NZD at DigiKey; hardly any at LCSC.
  Datasheet NOT read (analog.com does not answer), and speed is probably lower
  at 3 V, so it is a candidate only.
- TPC5120S16-TS7R-S (3PEAK, TSSOP-38): same headline figures as ADS7953 for
  9.12 NZD. Datasheet and pin compatibility not checked.

## Op-amp: 3 x TLV9064IDR (SOIC-14)

    tools/parts.py opamp 'ch=4' 'gbw>=10M' 'gbw<=100M' 'ib<=10p' 'vmin<=3.3' 'vmax>=3.3' 'vmax<=6' 'rr~out' 'pkg~SO' 'stock>=50'

C388176, 0.36, 7034 in stock. 10 MHz, 0.5 pA, 0.3 mV offset. Of 67 matches,
cheaper ones mostly have several mV of offset; faster ones add nothing here,
because the aperture limits edge speed. Datasheet (SBOS839) check: 0.5 pA bias,
10 MHz, 6 pF input capacitance in total, input range 0.1 V beyond both rails. Second source: TP2414-SR (C248721).

## Photodiode: SFH 2704

DigiKey lists active area, so it was used for the ranking: every in-stock
photodiode up to US$17.63 (597 of 656 parts), filtered to surface mount,
0.8-5 mm^2, sensitive at 600-680 nm. Single-unit DigiKey prices, 2026-12-26:

| Part | Area mm^2 | Price | Stock | Notes |
|---|---|---|---|---|
| **SFH 2704** | 1.51 | 0.93 | 14150 | cheapest match; 13.4 pF at 0 V |
| SFH 2704A | 1.51 | 1.19 | 5376 | |
| VEMD2704 | 1.51 | 1.36 | 11572 | Vishay; 17.6 pF at 0 V, about 0.51 A/W at 660 nm; near-equivalent, see below |
| VEMD6060X01 | 0.85 | 1.76 | 2490 | below the 1.0 mm width requirement |
| SFH 2705 | 3.4 | 2.00 | 55773 | |
| VEMD8080 | 4.5 | 2.36 | 8751 | |

VEMD2704 (datasheet 80304) has the same 2.0 x 1.8 x 0.6 mm body and active
area. Both datasheets recommend the same land pattern (two 1.9 x 0.4 mm pads, 1.0 mm
apart) and put the chip 0.15 mm off the package centre, with matching polarity
in the drawings, so one PCB footprint should take either.

At LCSC, SFH 2704 is C2833005: 0.63 at 10 off, 106 in stock.

## Controller

Not searched yet. Teensy 4.1 is the working choice.
