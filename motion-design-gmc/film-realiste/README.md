# Film réaliste « L'avance sur recours » (GMC Assurances – Bureau de Kondengui)

- Images : FLORA, modèle Seedream 5.5 (photos hyper-réalistes, personnages fictifs). Dossier `img/`.
- Voix : ElevenLabs – « Steve » (M. Ndongo, accent camerounais), « Tchala » (chauffeur), « Sandra Madie » (conseillère). Dossier `voix/`.
- Montage : `plan.py` (découpage, sous-titres, mixage audio) + `index.html` (moteur canvas : mouvements de caméra, étalonnage, grain, carte de fin).

## Refaire le rendu
```bash
B=/tmp/build && mkdir -p $B && cp -r index.html img ../src/logo.png ../src/montserrat.woff2 $B/
python3 -I plan.py voix $B
node ../src/render.js $B 916 video v916.mp4 30
node ../src/render.js $B 11 video v11.mp4 30
ffmpeg -i v916.mp4 -i $B/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -shortest GMC_film_realiste_9x16.mp4
```
