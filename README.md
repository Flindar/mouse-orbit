# mouse-orbit

Renders a turntable that looks like a person dragging the view with a mouse: uneven pulls, soft stops, short pauses, one small slip back. The model stands still and the lights follow the view.

![Four moments of the turn](example.jpg)

## Try it

```
blender -b -P orbit.py -- --model lantern.blend --out frames
```

`lantern.blend` comes from `example.py` in blender-shapes, or use any model of your own. Opens `.blend`, `.glb`, `.gltf`, `.fbx`, `.obj` and `.stl`. The camera, lamps and floor adjust to the size of the model. Without `--model` it turns Blender's monkey.

Look at a few frames first:

```
blender -b -P orbit.py -- --model lantern.blend --out test --still 0,30,55,80
```

## Options

- `--frames 110`: length of the turn
- `--width 806 --height 956`: picture size
- `--samples 24`: quality
- `--moves "3,24,80,3;28,46,90,8;..."`: every pull as start, end, degrees, tilt
- `--start 0 --step 3`, `--start 1 --step 3`, `--start 2 --step 3`: run three copies at once

Finished frames are kept, so you can stop it and go on later. Tested with `.blend` files and the built-in monkey in Blender 5.3.1. The other formats use Blender's own importers.

## The set

Start here: [character-starter](https://github.com/Flindar/character-starter), a simple viking and a plague doctor, one command to a finished video

1. [blender-shapes](https://github.com/Flindar/blender-shapes): build a detailed object from Python
2. [blender-hand](https://github.com/Flindar/blender-hand): a realistic hand that holds something
3. [impact-fx](https://github.com/Flindar/impact-fx): ice, shockwave, sparks and lightning
4. [mouse-orbit](https://github.com/Flindar/mouse-orbit): turn any model like a person with a mouse
5. [parallel-render](https://github.com/Flindar/parallel-render): render with several Blender processes, stop and resume
6. [studio-hud](https://github.com/Flindar/studio-hud): put it inside a 3D editor panel
7. [hit-sounds](https://github.com/Flindar/hit-sounds): make the sound
8. [html-to-mp4](https://github.com/Flindar/html-to-mp4): turn the page into a video

This is a cleaned up, simplified version of the code behind the character videos on [@8Flindar8](https://x.com/8Flindar8). It was written with Claude. The full characters from the videos are not included.

MIT license.
