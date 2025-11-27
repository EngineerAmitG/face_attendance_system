# Face Recognition Attendance System — Setup Notes

Quick notes for Windows users: the project uses the `face_recognition` Python package which depends on `dlib` and requires native C/C++ build tools to compile on Windows. If `face_recognition` is not installed you will see runtime fallbacks and friendly error messages.

Recommended ways to get `face_recognition` working on Windows:

Option A — Recommended (use conda)
- Create a new conda environment with Python 3.10 (or compatible):

```bash
conda create -n face-attendance python=3.10 -y
conda activate face-attendance
```

- Install a prebuilt dlib from conda-forge, then install the rest via pip:

```bash
conda install -c conda-forge dlib cmake -y
pip install face-recognition
pip install -r requirements.txt
```

Option B — Using pip on Windows (requires build tools)
- Install Visual Studio Build Tools (Desktop development with C++) and ensure `cl.exe` is on PATH.
- Install CMake (and make sure its executable is in PATH).
- Then run:

```bash
python -m pip install -r requirements.txt
```

If `dlib` fails to build with pip you can either install `dlib` from a prebuilt wheel (if available for your Python version) or use the conda flow above.

If you don't want to install `face_recognition`, the app will still run but face registration/recognition features will be disabled (you'll see a warning when the app starts).

If you want help installing these dependencies I can provide step-by-step guidance for your machine.
