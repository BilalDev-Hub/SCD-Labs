# Lab 11 — Git and GitHub

- **University:** UIT University, Department of Computer Science
- **Course:** CSE-301 — Software Construction and Development (Fall 2026)
- **Student:** Muhammad Bilal (`24SP-010-SE`)
- **Repository:** [https://github.com/BilalDev-Hub/SCD-Labs](https://github.com/BilalDev-Hub/SCD-Labs)

## Objective
To introduce students to Git and GitHub and enable them to create and manage a structured repository containing all semester lab work.

## Task 1
Create a public GitHub repository named `SCD-Labs` organizing all CSE-301 lab manuals, READMEs, and source code into a consistent folder structure:

```text
SCD-Labs/
├── README.md
├── .gitignore
├── Lab-01-Requirement-Elicitation/
│   ├── README.md
│   ├── Lab-Manual.pdf
│   └── Code/
├── ...
└── Lab-11-Git-and-GitHub/
    ├── README.md
    ├── Lab-Manual.pdf
    └── Code/
```

## Git & GitHub Workflow Applied
1. Reorganized all lab folders (`Lab-01` through `Lab-11`) with `README.md`, `Lab-Manual.pdf`, and `Code/`.
2. Added a root `.gitignore` to exclude `node_modules/`, `dist/`, Python caches, and runtime checkpoint files.
3. Extracted Python source code from Labs 03–09 PDFs and verified syntax and unit tests.
4. Initialized a local Git repository (`git init -b main`), staged files (`git add .`), and committed (`git commit`).
5. Created the public `SCD-Labs` repository on GitHub and pushed (`git push -u origin main`).

## Contents
- `Lab-Manual.pdf` — Completed Lab 11 manual
- `Code/` — Placeholder directory (`.gitkeep`; version-control and repository organization lab)
