# Broken Bank

A fictitious bank created to demonstrate, from end to end, two real and common vulnerabilities found in APIs:

1. **Weak JWT signing key** — allows for the forging of tokens with any role (e.g., becoming a "manager" without ever having logged in as one).
2. **IDOR / lack of ownership checks** — allows a user to view the statement of any account—not just their own—by simply changing an ID in the URL.

## How to run locally

```bashgit status
python -m venv venv
venv\Scripts\activate       # Windows
pip install flask pyjwt requests
python app.py
```

Visit `http://127.0.0.1:5000/mapa` to watch the attack unfold in real time.

## Demonstration

In a separate terminal, with the server running:

```bash
python ataque_1_recon.py
python ataque_2_forjar.py
```

Observe the map as it highlights each stage of the attack. Afterward, click the "Fix Vulnerability 1" and "Fix Vulnerability 2" buttons on the map itself, then run the attacks again to see the chain broken.

