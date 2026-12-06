# Michael Koppelmann Z23649817

import sys

import numpy as np 
import matplotlib.pyplot as plt
import matplotlib.animation as animation 

def image_load(filename):
    return plt.imread(filename)

def convert_bw(img):
    avg = np.mean(img, axis=2).astype(np.uint8)
    return np.repeat(avg[:, :, np.newaxis], 3, axis=2)

def image_gen(file, steps=30):
    img1 = image_load(file) 
    if img1.ndim != 3 or img1.shape[2] != 3:
        print("Error: the image must have shape (height, width, 3).", file=sys.stderr)
        exit(2)
    img2 = convert_bw(img1)
    svalues = np.hstack([np.linspace(0.0, 1.0, steps), np.linspace(1.0, 0, steps)])
    images = [np.uint8(img1 * (1.0 - s) + img2 * s) for s in svalues]

    while True:
        for img in images:
            yield img

filename = "florida-keys-800-480.jpg"

fig = plt.figure()
im = plt.imshow(image_load(filename), interpolation="none", animated=True)
imggen = image_gen(filename, steps=30)

def updatefig(*args):
    global imggen
    img_array = next(imggen)
    im.set_array(img_array)
    return(im,)

ani = animation.FuncAnimation(fig, updatefig, interval=60, blit=False, cache_frame_data=False)
plt.title("Color to B/W transition")
plt.show()
