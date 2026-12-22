# Dual-DAC Oscilloscope 3D Vector Renderer

Real-time 3D wireframe cube renderer driving an analog oscilloscope in **X-Y mode** using dual 8-bit parallel DAC outputs on a CircuitPython microcontroller.

## Overview
- Computes live 3D rotation matrices (`Rx`, `Ry`, `Rz`) and projects cube vertices onto the 2D X-Y plane.
- Linearly interpolates edges across 8-bit parallel GPIO ports (`Port8` on `GP0` and `GP8`, scaled to `[0, 255]`) to trace a continuous wireframe vector display on an analog oscilloscope.

## Hardware Setup
- CircuitPython-compatible microcontroller (RP2040 / Raspberry Pi Pico) with `ioport.Port8`
- Two 8-bit R-2R resistor ladder DACs wired to `GP0..GP7` (X channel) and `GP8..GP15` (Y channel)
- Analog oscilloscope configured in **X-Y mode**

## Run
Copy `oscilloscope_cube.py` as `code.py` onto the CircuitPython drive with the `ioport` module available.
