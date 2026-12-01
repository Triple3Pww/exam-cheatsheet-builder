# Step-by-Step Calculation Templates for Exam Cheatsheets

This reference provides universal, exam-tested derivation templates for common calculation problems across computer security, cryptography, and systems courses. Every template is strictly formatted with **Zero Tables** and **Zero LaTeX Dollar Signs** for flawless Canva pasting.

---

## Template 1: Caesar Cipher with Negative Modulo Inversion

### Governing Equations
- Encryption: `C = (P + k) mod 26`
- Decryption: `P = (C - k) mod 26`
- Negative Wrap Rule: When `(C - k) < 0`, compute `(C - k) + 26`.

### Walkthrough Format
```markdown
### Exercise X.Y: Caesar Cipher Decryption (Key k = 3)
- **Problem Statement:** Decrypt ciphertext character 'B' using Caesar cipher with key `k = 5`.
- **Step-by-Step Arithmetic:**
  - 1. Convert ciphertext letter to 0-indexed integer:
    `B -> index 1` (where A=0, B=1, ..., Z=25).
  - 2. Apply decryption formula:
    `P = (1 - 5) mod 26 = -4 mod 26`
  - 3. Resolve negative modulo:
    `-4 + 26 = 22`
  - 4. Map index 22 back to alphabet:
    `22 -> 'W'` (A=0, ..., W=22, X=23, Y=24, Z=25).
- **Verified Final Answer:** Plaintext letter is **'W'**.
```

---

## Template 2: Extended Euclidean Algorithm (Modular Multiplicative Inverse)

Used to find the private key exponent `d` in RSA such that `e * d = 1 mod phi(n)`.

### Step-by-Step Bullet Walkthrough (Replacing Tables)
```markdown
### Exercise X.Y: Modular Inverse via Extended Euclidean Algorithm
- **Problem Statement:** Find the modular inverse `d = 7^-1 mod 160`.
- **Step-by-Step Arithmetic:**
  - Initialize Extended Euclidean variables:
    `r0 = 160, t0 = 0`
    `r1 = 7,   t1 = 1`
  - Round 1:
    - Quotient: `q1 = 160 // 7 = 22`
    - Remainder: `r2 = 160 - (22 * 7) = 160 - 154 = 6`
    - Step coefficient: `t2 = t0 - (q1 * t1) = 0 - (22 * 1) = -22`
  - Round 2:
    - Shift: `r_prev = 7, r_curr = 6`
    - Quotient: `q2 = 7 // 6 = 1`
    - Remainder: `r3 = 7 - (1 * 6) = 1`
    - Step coefficient: `t3 = t1 - (q2 * t2) = 1 - (1 * -22) = 1 + 22 = 23`
  - Round 3 (Termination):
    - Remainder is 1 (`gcd = 1`). Algorithm stops.
    - Result before modulo: `t = 23`.
  - Positive Modulo Check:
    `23 mod 160 = 23` (already positive).
  - Verification:
    `e * d = 7 * 23 = 161`
    `161 mod 160 = 1` (Correct!).
- **Verified Final Answer:** Modular inverse `d` is **23**.
```

---

## Template 3: RSA End-to-End Cryptosystem Walkthrough

### Governing Equations
- Key Generation:
  - Modulus: `n = p * q`
  - Totient: `phi(n) = (p - 1) * (q - 1)`
  - Public Key: `(e, n)` where `gcd(e, phi(n)) == 1` and `1 < e < phi(n)`
  - Private Key: `(d, n)` where `e * d = 1 mod phi(n)`
- Encryption: `C = M^e mod n`
- Decryption: `M = C^d mod n`

### Walkthrough Format
```markdown
### Exercise X.Y: RSA Key Generation & Encryption
- **Problem Statement:** Given primes `p = 11`, `q = 13`, and public exponent `e = 7`. Encrypt plaintext `M = 9`.
- **Step-by-Step Arithmetic:**
  - 1. Calculate RSA Modulus `n`:
    `n = p * q = 11 * 13 = 143`
  - 2. Calculate Euler's Totient `phi(n)`:
    `phi(n) = (p - 1) * (q - 1) = (11 - 1) * (13 - 1) = 10 * 12 = 120`
  - 3. Calculate Private Exponent `d`:
    `d = e^-1 mod phi(n) = 7^-1 mod 120`
    Extended Euclidean: `120 = 17 * 7 + 1` -> `1 = 120 - 17 * 7` -> `d = -17 mod 120 = 103`.
  - 4. Encrypt Plaintext `M = 9`:
    `C = M^e mod n = 9^7 mod 143`
    - Modular Exponentiation:
      `9^1 = 9 mod 143`
      `9^2 = 81 mod 143`
      `9^4 = 81^2 = 6561 mod 143 = 126 mod 143` (or -17)
      `9^7 = 9^4 * 9^2 * 9^1 = 126 * 81 * 9 mod 143`
      `126 * 81 = 10206 mod 143 = 53`
      `53 * 9 = 477 mod 143 = 48`
- **Verified Final Answer:** Public Key = `(e=7, n=143)`, Private Key = `(d=103, n=143)`, Ciphertext `C = 48`.
```

---

## Template 4: Diffie-Hellman Key Exchange

### Protocol Steps
- Parameters: Prime `p`, Primitive Root Generator `g`.
- Secret Keys: Alice selects private `a`, Bob selects private `b`.
- Public Values Exchanged:
  - Alice sends `A = g^a mod p`
  - Bob sends `B = g^b mod p`
- Shared Symmetric Key Derivation:
  - Alice computes `K = B^a mod p`
  - Bob computes `K = A^b mod p`
  - Both equal `g^(a * b) mod p`.

---

## Template 5: Feistel Round Decryption Inversion Proof

Used in DES and Feistel block ciphers.

### Derivation Steps
```markdown
### Exercise X.Y: Feistel Round Decryption Proof
- **Problem Statement:** Prove that Feistel decryption recovers `L_{i-1}` and `R_{i-1}` from `(L_i, R_i)` using round key `K_i`.
- **Step-by-Step Rationale:**
  - Feistel Encryption Round `i` definitions:
    1. `L_i = R_{i-1}`
    2. `R_i = L_{i-1} XOR F(R_{i-1}, K_i)`
  - Decryption Recovery:
    - Step 1 (Recover `R_{i-1}`): Directly by definition 1, `R_{i-1} = L_i`.
    - Step 2 (Recover `L_{i-1}`): Substitute `R_{i-1} = L_i` into definition 2:
      `R_i = L_{i-1} XOR F(L_i, K_i)`
    - Step 3 (Isolate `L_{i-1}`): XOR both sides by `F(L_i, K_i)`:
      `R_i XOR F(L_i, K_i) = L_{i-1} XOR F(L_i, K_i) XOR F(L_i, K_i)`
    - Step 4 (Involution Property): Since `X XOR X = 0` and `Y XOR 0 = Y`:
      `L_{i-1} = R_i XOR F(L_i, K_i)`
- **Verified Final Answer:** Proven. Round inversion holds identically without needing `F^-1`.
```

---

## Template 6: Stack Buffer Overflow Offset Derivation (32-bit x86)

Used in software security and binary exploitation.

### Memory Layout (High to Low Addresses):
```
[Parameters]
[Return Address (Saved EIP) - 4 bytes]
[Saved Base Pointer (Saved EBP) - 4 bytes]
[Compiler Alignment Padding - P bytes]
[Local Buffer - B bytes]  <-- Input writes upward from buffer start
```

### Offset Formula
```markdown
Offset to Overwrite EIP = Buffer_Size (bytes) + Alignment_Padding (bytes) + Saved_EBP (4 bytes)
```

### Exploit Payload Structure
```markdown
Payload = [NOP Sled (0x90...)] + [Shellcode] + [Padding Bytes] + [Target Return Address]
```
