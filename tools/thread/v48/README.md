v48–v50 additions (applied on top of the v47 artifact build):
- patch_ob.py: Hulul Onboarding project (own page case/onboarding.html in a full-bleed iframe under the case bar), COVAR, dark case bar CSS.
- ps.*: the problem statement block injected at the top of #problem in case/onboarding.html (the rest of that page is Andrew's file, unchanged).
- music.js / music.css: lo-fi loop in the projects (#work, .th-proj and open case), Music on/off button; appended inside the app script and css.
- synth.py / loop.py: original music, music/lofi-study.mp3 is 3 copies of a 26.67 s loop; the player loops [0.5L, 1.5L].
- Project order and Workspace hidden: done in state; live rows get it once via mig() in web.py (d.mig1 flag).
- kn.js / kn.css: notes book paper sound, page bend, click / tap / arrow keys to turn (thStack patched in the app to set --cv and call __knTurn).
