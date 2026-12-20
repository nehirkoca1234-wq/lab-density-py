# 3D Geometric Modeling & Density Error Analysis

A desktop GUI application built with Python and Tkinter as a **first-year Physics I Laboratory midterm assignment**. It calculates volume, density, and propagated uncertainty for rectangular prisms and cylinders, with an interactive 3D wireframe preview.

- **Course:** Physics I Laboratory (1st Year — Midterm Project)
- **Type:** Desktop application (Tkinter; runs locally, not hosted on GitHub Pages)

## Features
- Shape selection: Rectangular Prism and Cylinder
- Mass, balance uncertainty (±Δm), dimensions, and caliper uncertainty (±Δl) inputs
- Error propagation for volume (ΔV), density (ρ), relative error, and absolute error (±Δρ)
- Interactive 3D wireframe canvas with drag-to-rotate controls

## Formulas

    Prism:    V = a · b · c
    Cylinder: V = π · r² · h
    Density:  ρ = m / V

    ΔV/V (prism)    = sqrt((Δl/a)² + (Δl/b)² + (Δl/c)²)
    ΔV/V (cylinder) = sqrt((2·Δl/r)² + (Δl/h)²)
    Δρ/ρ            = sqrt((Δm/m)² + (ΔV/V)²)

## Run Locally
Requires Python 3 (standard library only: `tkinter`, `math`).

```bash
python app.py
