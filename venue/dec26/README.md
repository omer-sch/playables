# Venue Dec26 playables (Asana "Dec26_playable" 1221470432605562, Limor, 14 Dec 2026)
- Kits: Drive Events_Files (LiveEvent003571, 000601, 000595, 000586, 003536, LinkEvent000109).
- `tools/normalize.py <kitDir> <outDir>`: merges multi-spot items (Biscuit3 x7, Lantern x4, Flower x2...) into one layer per item, renames Frame.001 -> Frame2.
- `../nov26/pack.py <normKit> <EventId> specs/spec_<id>.json pack.json`, then `../nov26/build.py pack.json events/<id>.json <out>.html`.
- `assets/`: Limor's request cards (req_*), end avatars (av_*, Higgsfield GPT Image 2.6 from each card's portrait), music (ElevenLabs Music v2.5, 34 s seamless loops).
- New engine options (engine_nov.js): stickerRatio (wide request card over the room on phones), intro.low (card at the bottom of the room), endBgFinal (blurred final design as the full-screen end backdrop); markers under the open card row hide; the intro-dismissing tap never reaches a marker.
