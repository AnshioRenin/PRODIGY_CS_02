# Task 02 — Image Encryption Tool (Pixel Manipulation)

**Prodigy InfoTech | Cybersecurity Internship**

A Python tool that encrypts and decrypts images by manipulating their pixel values. The user supplies an image and an integer key (0–255); the tool then applies a reversible mathematical operation to every pixel and optionally shuffles pixel positions so the output is visually unrecognisable.

## How it works

An image is just a grid of pixels. Each pixel is three numbers (Red, Green, Blue), each between 0 and 255. To "encrypt" an image we apply a reversible mathematical transformation to those numbers; to "decrypt" we run the operation in reverse.

This tool supports two reversible operations:

| Mode | Encrypt | Decrypt | Notes |
|---|---|---|---|
| **XOR** | `pixel ⊕ key` | `pixel ⊕ key` | Symmetric — same operation both ways |
| **ADD** | `(pixel + key) mod 256` | `(pixel − key) mod 256` | Modular arithmetic, wraps around |

In addition, the tool can shuffle every pixel's position using a permutation seeded by the key. Same key = same permutation = same inverse permutation, so it's perfectly reversible.

## Install dependencies

```bash
pip install Pillow numpy
```

## How to run

```bash
python3 image_encryptor.py
```

Then follow the prompts:

```
What would you like to do?
  1. Encrypt an image
  2. Decrypt an image
  3. Exit
Choice (1/2/3): 1
Input image path: my_photo.jpg
Output image path (e.g. output.png): encrypted.png

Math operation:
  1. XOR each pixel with the key (recommended)
  2. ADD/SUB the key to/from each pixel value
Choice (1/2): 1
Encryption key (0-255): 123
Also scramble pixel positions? [Y/n] y

  Encrypted image saved to: encrypted.png
```

To decrypt, run again and choose option **2**, using **the same key and operation**.

## Important

- Always save the encrypted image as **PNG**. JPEG is lossy — it changes pixel values when saving, which breaks decryption. PNG is lossless and round-trips perfectly.
- The key must be the same number you used to encrypt. If you forget it, the image cannot be recovered.
- This is for educational use. Real image encryption in production uses AES on the file bytes, not pixel-level math.

## Implementation notes

- `xor_pixels(arr, key)` — vectorised XOR over the whole NumPy array.
- `add_pixels(arr, key, decrypt)` — modular add/subtract.
- `swap_pixels(arr, key, decrypt)` — shuffles pixels using `numpy.random.default_rng(seed=key).permutation(n_pixels)`; inverse permutation reverses it.
- Pipeline order matters: when encrypting we apply math op → swap; when decrypting we apply unswap → math op.

## Files

| File | Purpose |
|---|---|
| `image_encryptor.py` | The program |
| `README.md` | This documentation |
