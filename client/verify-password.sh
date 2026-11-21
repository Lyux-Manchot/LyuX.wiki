#!/bin/bash
# Test PAM authentication via su
python3 - << 'EOF'
import subprocess

p = subprocess.Popen(["su", "-", "lucas.martin", "-c", "whoami"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
stdout, stderr = p.communicate(input="Lyux2026!\n")
print("Returncode:", p.returncode)
print("Stdout:", stdout.strip())
print("Stderr:", stderr.strip())
if p.returncode == 0 and "lucas.martin" in stdout:
    print("SUCCESS: Password Lyux2026! verified via PAM!")
else:
    print("FAILURE: Password failed!")
EOF
