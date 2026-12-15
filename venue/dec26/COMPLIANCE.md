# Venue Dec26: compliance check against every rule (15 Dec)

## Emily / client layout standard (venue-playable-layout-standard.md, "unwatchable" round 4 Nov)
| Rule | Dec26 | How checked |
|---|---|---|
| Room = square that fits the screen, centred | Same as approved Nov26 at every size | measure.js vs Nov26 3422: identical room rect at 1920x1080, 1366x768, 2560x1440, 390x844, 320x568, 768x1024, 844x390 |
| Outside the square = same room photo blurred, true colours | Unchanged engine | sweep frames |
| Desktop/landscape: ONE row of cards along the room bottom, ~3% above the edge, cards ~10.5% (up to 15.5% small landscape), gaps ~15% | 9.4% / 15% gap, one row (identical to Nov26); 844x390: 15.4% | measure.js |
| Phones: balanced grid under the room (12 px gap), 5+4 | 5+4, 12 px gap at 390x844 (identical to Nov26) | measure.js + sweep "balanced grid" |
| Tablets portrait: same grid, bigger, bottom-aligned overlapping the lower room | Identical to Nov26 at 768x1024 | measure.js |
| Markers, labels inside the room square | Yes | sweep (23 sizes) |
| End card full screen at every size | Yes; backdrop now = final design blurred (no seams on ultrawide) | sweep + 3440 frames |
| Only chrome over gameplay: small VENUE logo + "Tap one of the + and start designing" pill | Yes, pill behaves exactly like approved Nov26 | after-intro frames |
| Gate: 23-size sweep + side-by-side with the approved unit | Done | sweep_results + side-by-side pictures |

## Limor's Dec26 brief
| Brief | Dec26 |
|---|---|
| A request at the start (her examples or new) | Her 6 cards (595 = clean re-render of her card, same text and person) |
| Different sounds per playable | 6 different music tracks; SFX = approved set |
| Same avatar comes back at the end | Same person as each request card, on the frame (VL-27) |
| Great Job / Time to see your score! / Download Venue | Yes, same as approved Nov26 end card |
| Star shows ??? | Yes |
| Event files from Events_Files | Yes, the 6 linked kits |

## Feedback ledger (VL-01 ... VL-35) and standing rules
- VL-01 strings: string sheet, every text traced. VL-03 labels: plain visible objects (586 "Cabinets", holder parts: Holder rings / columns / bases; 3536 Floor marker on open floor; 3571 Countertop marker moved onto the counter; 595 Floor marker onto the floor).
- VL-04 balanced text: request cards are Limor's own; pill identical to approved Nov26.
- VL-05 pops: Beautiful! / Great choice! / Looks amazing!, 3 per playable, no icon (pops.js).
- VL-06/22 no hand on the end card, no hand during the intro (intro_idle.js), no pointing avatars.
- VL-16 markers apart and off the edges (pack.py spacing + sweep).
- VL-17 full gate before anything is posted: nothing posted yet.
- VL-18/21 intro waits for the first tap, markers held; VL-31 that tap never opens a marker (introtap.js 54/54).
- VL-19 VENUE logo kept on every screen. VL-20 logo opens the store only from the first pick (logo_test.js).
- VL-23 different music; VL-25 end-card line spacing = Nov26; VL-27 avatar rests on the frame edge.
- Preferences: no background-on-background (cards are transparent cut-outs; 595 dark rim removed by re-render), assets at the approved Nov26 resolution, sizes < 5 MB.
- Not changed on purpose (approved look): marker style, tray placement, tutorial hand during play, end-card proportions.

- Label of the tapped marker stays under it while the cards are open (approved Nov26 behaviour); it hides only if it would sit under the card row or names another object.
- Request cards: same size on every unit (88% of the room); the 3 'low' units (586, 595, 601) sit at the room bottom so the candles / cat print / flowers stay visible; 595 on portrait phones is 84% wide so the cat print reads.
