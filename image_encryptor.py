"""
Task-02 : Image Encryption Tool (Pixel Manipulation)
Prodigy InfoTech Cybersecurity Internship

A simple image encryption / decryption tool that scrambles an image by
manipulating its pixel values. Two modes are provided:

  * XOR  - Each pixel channel is XOR-ed with an integer key (0-255).
           XOR is symmetric: encrypt and decrypt use the same operation.
  * ADD  - A modular add is applied to each pixel value (encrypt = +key,
           decrypt = -key).  Wraps around with modulo 256.

The image is also optionally scrambled by swapping pixels using a
pseudo-random permutation seeded by the key, so the output is visually
unrecognisable while still being perfectly reversible.

Usage:
    python3 image_encryptor.py
"""

import os
from PIL import Image
import numpy as np


# ---------------------------------------------------------------------------
# Core encryption primitives
# ---------------------------------------------------------------------------

def xor_pixels(arr: np.ndarray, key: int) -> np.ndarray:
    """XOR every pixel value with ``key`` (0-255). Symmetric operation."""
    return np.bitwise_xor(arr, key).astype(np.uint8)


def add_pixels(arr: np.ndarray, key: int, decrypt: bool = False) -> np.ndarray:
    """Add (or subtract) ``key`` to every pixel value, modulo 256."""
    k = -key if decrypt else key
    return ((arr.astype(np.int16) + k) % 256).astype(np.uint8)


def swap_pixels(arr: np.ndarray, key: int, decrypt: bool = False) -> np.ndarray:
    """
    Shuffle pixels using a permutation seeded by ``key``. Reversing with the
    same key restores the original order.
    """
    h, w = arr.shape[:2]
    n_pixels = h * w
    flat = arr.reshape(n_pixels, -1)

    rng = np.random.default_rng(seed=key)
    permutation = rng.permutation(n_pixels)

    if decrypt:
        # Build the inverse permutation.
        inverse = np.empty_like(permutation)
        inverse[permutation] = np.arange(n_pixels)
        shuffled = flat[inverse]
    else:
        shuffled = flat[permutation]

    return shuffled.reshape(arr.shape)


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------

def process_image(
    input_path: str,
    output_path: str,
    key: int,
    mode: str = "xor",
    decrypt: bool = False,
    do_swap: bool = True,
) -> None:
    """
    Encrypt or decrypt ``input_path`` and save the result to ``output_path``.

    mode    : "xor" or "add"
    decrypt : False = encrypt, True = decrypt
    do_swap : also shuffle pixel positions (more secure visually)
    """
    if not (0 <= key <= 255):
        raise ValueError("Key must be an integer between 0 and 255.")
    if mode not in ("xor", "add"):
        raise ValueError("mode must be 'xor' or 'add'.")

    image = Image.open(input_path).convert("RGB")
    arr = np.array(image)

    if decrypt:
        # Reverse the operations applied during encryption.
        if do_swap:
            arr = swap_pixels(arr, key, decrypt=True)
        if mode == "xor":
            arr = xor_pixels(arr, key)
        else:  # add
            arr = add_pixels(arr, key, decrypt=True)
    else:
        # Encrypt: math op first, then shuffle positions.
        if mode == "xor":
            arr = xor_pixels(arr, key)
        else:  # add
            arr = add_pixels(arr, key, decrypt=False)
        if do_swap:
            arr = swap_pixels(arr, key, decrypt=False)

    Image.fromarray(arr).save(output_path)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def ask_int(prompt: str, lo: int, hi: int) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
            if lo <= value <= hi:
                return value
            print(f"  ! Please enter an integer between {lo} and {hi}.")
        except ValueError:
            print("  ! That isn't a valid integer.")


def ask_yes_no(prompt: str, default: bool = True) -> bool:
    suffix = " [Y/n] " if default else " [y/N] "
    raw = input(prompt + suffix).strip().lower()
    if not raw:
        return default
    return raw.startswith("y")


def main() -> None:
    print("=" * 60)
    print("    IMAGE ENCRYPTION TOOL  (Pixel Manipulation)")
    print("            Prodigy InfoTech  -  Task 02")
    print("=" * 60)

    while True:
        print("\nWhat would you like to do?")
        print("  1. Encrypt an image")
        print("  2. Decrypt an image")
        print("  3. Exit")
        choice = input("Choice (1/2/3): ").strip()

        if choice == "3":
            print("Goodbye!")
            break
        if choice not in ("1", "2"):
            print("  ! Choose 1, 2 or 3.")
            continue

        in_path = input("Input image path: ").strip().strip('"')
        if not os.path.isfile(in_path):
            print(f"  ! File not found: {in_path}")
            continue

        out_path = input("Output image path (e.g. output.png): ").strip().strip('"')
        if not out_path:
            base, ext = os.path.splitext(in_path)
            suffix = "_encrypted" if choice == "1" else "_decrypted"
            out_path = base + suffix + (ext or ".png")
            print(f"  -> Using default: {out_path}")

        print("\nMath operation:")
        print("  1. XOR each pixel with the key (recommended)")
        print("  2. ADD/SUB the key to/from each pixel value")
        op_choice = input("Choice (1/2): ").strip()
        mode = "xor" if op_choice != "2" else "add"

        key = ask_int("Encryption key (0-255): ", 0, 255)
        do_swap = ask_yes_no("Also scramble pixel positions?", default=True)

        try:
            process_image(
                input_path=in_path,
                output_path=out_path,
                key=key,
                mode=mode,
                decrypt=(choice == "2"),
                do_swap=do_swap,
            )
            verb = "Encrypted" if choice == "1" else "Decrypted"
            print(f"\n  {verb} image saved to: {out_path}")
        except Exception as e:
            print(f"  ! Error: {e}")


if __name__ == "__main__":
    main()
