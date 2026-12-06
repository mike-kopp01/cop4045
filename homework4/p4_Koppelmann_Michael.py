# Michael Koppelmann Z23649817

import numpy as np 
from image_blur import image_load, image_save, img_blur, fmt_save_filename, show_imgs

def img_miniature(img, levels=(25, 15, 9, 5, 1, 1, 5, 11)):
    if len(set(levels)) < 3:
        raise ValueError("use at least three different blurring levels")
    h = img.shape[0]
    nslices = len(levels)
    bounds = np.linspace(0, h, nslices + 1).astype(int)

    result = img.copy()
    blurred = {}
    for k, level in enumerate(levels):
        if level <= 1:
            continue
        if level not in blurred:
            blurred[level] = img_blur(img, np.ones((level, level)))
        r0, r1 = bounds[k], bounds[k + 1]
        result[r0:r1] = blurred[level][r0:r1]
    return result

def main():
    fn = "Grand_Teton-800-480.jpg"
    img = image_load(fn)
    mini = img_miniature(img, levels=(25, 15, 9, 5, 1, 1, 5, 11))
    saved_filename = fmt_save_filename(fn, "miniature")
    image_save(saved_filename, mini)
    print("File {} saved with miniature effect to {}.".format(fn, saved_filename))
    loaded = image_load(saved_filename)
    show_imgs(img, loaded)


if __name__ == "__main__":
    main()
