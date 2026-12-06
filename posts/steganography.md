---
title: "Hidden in Plain Sight: Hiding Text Inside a PNG Image"
tags: [steganography, PNG, least significant bit, data hiding, cybersecurity]
---

## Introduction

When someone opens a picture on their computer, they usually only think about what the picture shows. However, an image can also contain a hidden message that is not obvious just from looking at it. My blog topic is steganography, which is the practice of hiding information inside something else. For this project, I focused on hiding a text message inside a PNG image using least significant bit, or LSB, steganography. I wanted to explore how this works through a small experiment and explain the results in a way that someone new to the topic can understand.

Digital images contain pixels, and those pixels use numbers to represent colors. With LSB steganography, a tool changes the lowest-value bits of some of those numbers to store a message. These changes can be small enough that the image still looks the same to a person viewing it. PNG is useful for this investigation because it uses lossless compression, which preserves the image's pixel values when it is saved without other changes. However, preserving the picture's appearance does not necessarily mean the file will have the same size.

This topic matters because the visible contents of a file do not always tell the whole story. Learning about hidden information can help people understand why cybersecurity involves examining data beyond what appears on the screen. It also shows an important difference between hiding information and encrypting it. Encryption protects the meaning of a message, while steganography tries to hide the fact that the message exists. A hidden message is not automatically encrypted or protected from someone who knows how to extract it. The Stegano documentation makes this distinction clear when explaining its message-hiding tools.

My main question was **how can a PNG carry text, and what happens to its appearance and file size?** I started with the same two words in a short message and a long one. Then I tried a second long message with exactly the same number of bytes. That last comparison turned out to explain the biggest difference in the results.

## Experiment setup

The test ran on an x86-64 Linux computer with Python 3.12.16, Pillow 13.0.0 and zlib 1.3.2. To repeat it, download [the Python script](png_test.py) into an empty folder, install Pillow with `python -m pip install Pillow==13.0.0` and run `python png_test.py`. The script writes the text files, PNGs and difference maps there.

1. Make a 256 × 256 color gradient. Red increases from left to right, green increases from top to bottom, and blue stays at 160. A smooth background makes it easier to look for a change in the top rows. Save an untouched control.
2. Create three ASCII text files. Use `GAME ON!` once, repeat it 1,024 times, then generate 8,192 mixed-case letters with random seed 115. Start each test from a fresh copy of the gradient.
3. Put a three-byte marker, `LSB`, and a two-byte message length before the text. Starting at the upper left, go across each row in red, green, blue order. Store one bit in the last binary digit of each color value. For example, blue at 160 stays 160 for a zero and becomes 161 for a one.
4. Save every PNG at compression level 6. Reopen each file from disk and read the low bits in the same order. Check for the marker, read the length, and compare every recovered byte with the input. Measure the saved file size and compare the color values with the control.

## Findings

| Text inside PNG | Text bytes | PNG bytes | Increase over control | Changed color values | Recovery |
|---|---:|---:|---:|---:|---|
| None | 0 | 759 | 0 | 0 | No marker |
| GAME ON! | 8 | 859 | 100 | 34 | Exact match |
| GAME ON! repeated | 8,192 | 1,141 | 382 | 27,300 | Exact match |
| Mixed letters | 8,192 | 16,643 | 15,884 | 29,618 | Exact match |

Each pixel has three color values. The biggest change to any one value was **1 on a scale of 0 to 255**. The short test used 104 values because the eight text bytes and five header bytes contained 104 bits. Only 34 values changed. The other 70 already ended in the bit the script needed.

## What changed in the picture?

These screenshots show the original, the encoded copy and a difference map. The map multiplies each absolute difference by 255 so a one-step change shows up brightly. Black means all three values stayed the same.

![Short message comparison showing a few bright marks at the upper left](short-comparison.png)

The short message fits in the first 35 pixels. Look at the top left of the otherwise black panel.

![Repeated message comparison showing vertical stripes in the top third of the difference map](repeat-comparison.png)

The repeated phrase leaves stripes. Each row holds 768 bits, exactly 12 copies of the 64-bit phrase, so the message pattern lines up from row to row.

![Mixed letters comparison showing scattered colors across the top third of the difference map](mixed-comparison.png)

Both long messages reach the same point in the picture. The mixed letters leave a speckled pattern. In the middle panel, the boundary where the message ends is hard to see.

## Why did the file sizes differ?

The two long messages used exactly the same number of color values, yet their PNGs differed by **15,502 bytes**. The stripes help explain why. PNG compression can represent repeated patterns efficiently. The mixed letters broke up the smooth gradient in a less predictable way, leaving fewer patterns to reuse. The file grew by more than the size of the text itself.

## Conclusion

All three messages survived saving and reopening the PNG. The copies looked much alike, but the number of bytes on disk depended on both the length and the pattern of the text. File size alone would have been a poor way to estimate how much was hidden.

This test used one generated gradient and a decoder that knew the marker and reading order. It did not test an unknown classmate’s image. A missing marker rules out this particular header at the starting point. It tells us little about other hiding methods. Anyone who knows this format can read the text without a password.

## References

1. Kaspersky. "What is steganography? Definition and explanation."
   https://www.kaspersky.com/resource-center/definitions/what-is-steganography

2. World Wide Web Consortium (W3C). "Portable Network Graphics (PNG) Specification (Third Edition)."
   https://www.w3.org/TR/png/

3. Stegano. "Presentation."
   https://stegano.readthedocs.io/en/latest/
