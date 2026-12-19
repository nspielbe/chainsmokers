# Boston at 6:17

BUILD617’s invitation to The Chainsmokers for Boston Tech Week.

The [website](getthechainsmokersonbuild617.com/dist/) uses plain HTML, CSS and JavaScript. The files in `dist/` are the editable source. All images, fonts, licenses and the full recording of “Let Boston Open for You” are included.

## Preview

From the repository root, run

```sh
python3 -m http.server 6170 --bind 127.0.0.1 --directory getthechainsmokersonbuild617.com/dist
```

Open [the local invitation](http://127.0.0.1:6170/). The reply buttons open a draft in the visitor’s email app. To host the page, serve `getthechainsmokersonbuild617.com/dist/` as the web root.

## Other files

- Run `python3 tools/export_offline.py` to create a standalone copy at `output/Boston-at-617.html` with the recording, artwork and fonts embedded. External episode links still need an internet connection.
- `output/audio/render-demo.py` generates the original 17-second demo with NumPy and lameenc. The site plays the separate three-minute recording in `dist/`.
