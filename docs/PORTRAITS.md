# Painted portraits that look like the person, with nobody's approval

Albert, 31 Dec 2026 23:14 ET, on eleven Marvell portraits made from vague words: "These portraits are no good, plus I need you to automate the system that you look at the pictures and build a real resemblance-based portrait autonomously and automatically without my approval".

| Step | Who | What |
|---|---|---|
| 1 Look | art-director (a helper with the cloud browser) | Opens two or three pages that NAME the person beside the photo (leadership page, official biography, captioned news photo), at the age the scene needs, and looks at the photo on the page |
| 2 Write | art-director | `portraits.py new`, then the features seen and one paragraph made only from them |
| 3 Paint | art-director | Four candidates from those words in the film's `portrait_style`, by the usual cloud picture run |
| 4 Compare | a helper that did not write the words, where one is free | Opens the same pages again and judges each feature: `portraits.py look ...` |
| 5 Decide | the tool | PASS, REPAINT (three rounds at most) or NO FACE: an object, a place or the person from behind, with the name on screen |

- **What holds it:** `scripts/precheck.py` runs `portraits.py check` at the pictures stage: a portrait nobody compared, one repainted since, or one that failed stops the pictures review. Albert is not asked; he sees the faces in the film.
- **Photos are only looked at.** Never downloaded, saved, cropped, put in a sheet or the film, or given to a picture model. Who it is comes from the page's caption, never from recognising a face.
- **Only** adults known for the public role the film is about. Head and shoulders, business clothes, plain painted ground: not in a place or an act nobody recorded (no courtroom, no handshake). Plainly a painting, labelled PAINTED PORTRAIT.
- **Words decide the likeness.** Hair (colour, length, parting, grey), hairline, face shape, brows, eyes, glasses, nose, mouth, ears, facial hair, build. Anthropic's portraits, painted from a detailed paragraph, matched a captioned photo; Marvell's ("dark jacket, early fifties") matched nobody, and two men got one face.
- **Limit:** a painting made from words resembles; it is not an exact copy of a face. That is why a person who does not pass gets no face.

## The bar (Albert, 31 Dec 2026 23:42 ET: "portraits to be a true like resemblance.")
- Beside the six features that must match, at most ONE other may be only near; none may miss.
- The last question before PASS: would someone who knows the person name them without the label? If not, it is a REPAINT, whatever the features say.
