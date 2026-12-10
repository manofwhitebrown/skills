# Instagram carousel specs and what the data says

> Status: the platform facts below came from the original skill and have **not** been re-verified in this upgrade. Items tagged [VERIFY] should be checked against Instagram's current help pages before you rely on them. Engagement figures from third-party samples are directional, not guarantees.

- **Size:** 1080 x 1350 px (4:5 portrait) for every slide; all slides in a carousel must share one ratio. The script outputs exactly this.
- **Slide count [VERIFY]:** Instagram allows up to 20 (raised from 10 in 2024). Published engagement data (FeedHive sample) found 4-5 slides safest, 3 slides also strong, and 8-10 fine; 2 slides and padded long carousels did worse. Make every slide earn its place.
- **Files:** upload PNG or JPEG in order, RGB. Instagram does not accept PDFs.
- **Caption:** the platform limit is 2,200 characters (`qa_export.py` checks it). For saves-objective educational carousels a fuller caption (about 400+ characters) is a reasonable starting point **[TEST]**; keep the first line a hook because only the first lines show.
- **Hashtags:** 3-5 relevant ones is the house rule [VERIFY current platform guidance].
- **Alt text:** you can set it per slide under Advanced settings. `alt-text.txt` has one line per slide to paste in. Describe what the slide shows; do not stuff keywords or hashtags.
- **Safe zone [VERIFY]:** the profile grid crops 4:5 posts to a narrower thumbnail. Keep the cover's key text and figure within the centre. `qa_export.py --sheet` writes `cover-grid-preview.png`, a centred 3:4 crop, as a rough check; confirm in the app.
- **Saves and shares:** the takeaway CTA is chosen from the post's primary objective (see `strategy.md`), not a default question. Do not invite fake debate.
- **Credit line:** keep the "Anatomy art" credit in the caption (required by the CC BY 4.0 licence on the detailed atlas).

- **Alt text:** write the essential information in the first ~100 characters in case the field trims long text [VERIFY the current limit].
- **Posts-only:** nothing in this workflow requires Reels, video or a face on camera. Story stickers are an optional extra.
