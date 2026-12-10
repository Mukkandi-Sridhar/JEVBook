# Pothi.com order (December 2026)

Five more copies of *Ship Real AI*, ordered on pothi.com after the first local print run came back with a poor cover.

| Pothi step | File | Choose |
|---|---|---|
| 1. Upload interior | `../print-india/interior-india-bw.pdf` (193 pages, black and white) | size **6.93 x 9.84 (based on file uploaded)** = B5, portrait |
| 2. Upload cover | `cover-pothi-9.65mm.pdf` | |
| 3. Enter details | | paperback, perfect binding, black-and-white interior, gloss or matte lamination |

The cover is built by `python3 cover/pothi_wrap.py --spine-mm 9.65`: Pothi's 0.2 in bleed, spine 0.001968 in per page (193 pages = 9.65 mm), trimmed to exactly Pothi's 14.64 x 10.24 in,
flattened to one 600 dpi image so the press cannot mishandle the transparency. If Pothi's cover step asks for another
spine width, rerun with that number. `cover-pothi-9.65mm-guides.pdf` marks trim, spine and safe area: do not upload it.
