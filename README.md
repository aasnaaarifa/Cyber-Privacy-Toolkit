# Cyber Privacy Toolkit
A Python/Tkinter desktop application for password management and privacy awareness, reconstructed from the original semester-two academic project documentation.

## Features
- Local SQLite password vault with Fernet encryption of passwords and master-password key derivation (PBKDF2).
- Customizable password generator using Python secrets.
- Rule-based strength analyzer and illustrative brute-force estimate.
- Public username profile links for manual footprint verification (not automated account detection).
- Matplotlib password-strength dashboard.

## Run
Install Python 3.10+ with Tkinter, then run:

```sh
python -m pip install -r requirements.txt
python app.py
```
On Linux, Tkinter may require the distribution's python3-tk package. On Windows, run `run.bat` after installing dependencies. First launch creates a local vault in your home directory; remember your master password. Website and username metadata are not encrypted. No real credentials are included. This is an educational prototype, not an audited password manager; use dummy credentials for demonstrations.

## Tests
`python -m unittest -v`

## Reconstruction notes
The original source was unavailable. This version preserves the five-module workflow and dark interface concept, with improved password generation and encrypted password storage. The footprint feature uses manual verification rather than claiming live account detection. Strength estimates are heuristic, not guarantees.
