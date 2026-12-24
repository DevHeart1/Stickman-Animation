# Jingle Bells: the sound and ending fix

The delivered video (captions + thumbnail) was kept; its soundtrack was remade and its last shot replaced.

- `score.py`: the song itself (verse and chorus, F major), arranged section by section to the story. Uses `engine/tools/band.py`.
- `mix.py`: raw voiceover at 1.012 s, the score, effects, master to -9.7 LUFS.
- `story.js`: the last shot (frames 2189 to 2304 of the video): couple, sleigh, trotting horse, Earth.
- `timing.json`: word timing of the voiceover.

Rebuild (WORK is any scratch folder; `apt install fluidsynth musescore-general-soundfont`):

    python3 projects/jingle-bells/mix.py WORK                 # needs WORK/es (earshot effects, see mix.py)
    node engine/tools/render.mjs jingle-bells WORK/shot 0-115
    # then join: frames 0-2188 of the original video + WORK/shot, with WORK/mix.wav as the sound

Not changed: the sleigh race at 0:14 to 0:18 still has the old horse animation.
