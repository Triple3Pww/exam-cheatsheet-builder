# Sample Lecture Module: Symmetric Cryptography & Block Ciphers

> **Canva & Revision Guide:**
> - High-yield exam reference module demonstrating the required cheatsheet architecture.
> - Formatted strictly with **Zero Tables** and **Zero LaTeX Math Delimiters** for direct Canva text box (`T`) pasting.

---

## 1. Cryptographic Foundations & Core Principles

- **Kerckhoffs's Principle:** A cryptosystem must remain secure even if everything about the design, algorithm, and hardware implementation is publicly known, provided only the secret key remains confidential.
- **Shannon's Dual Security Properties:**
  - **Confusion:** Obscures the mathematical relationship between the plaintext, secret key, and ciphertext. Achieved primarily through non-linear substitution boxes (S-Boxes).
  - **Diffusion:** Dissipates the statistical structure of plaintext across the entire ciphertext space. A single plaintext or key bit change should randomize roughly 50% of ciphertext bits (Avalanche Effect). Achieved via permutations, bit-level transpositions, and matrix multiplications.

---

## 2. Block Cipher Architectures

- **Feistel Network Architecture:**
  - **Design Mechanism:** Splits plaintext block into two halves `(L_0, R_0)`. In each round `i`: `L_i = R_{i-1}` and `R_i = L_{i-1} XOR F(R_{i-1}, K_i)`.
  - **Core Advantage:** Structural self-inversion. Decryption is identical to encryption, executing the identical round function `F` with subkeys in reverse order (`K_16` down to `K_1`). `F` does not need an inverse.
  - **Representative Examples:** DES, 3-DES, Blowfish, Twofish.

- **Substitution-Permutation Network (SPN):**
  - **Design Mechanism:** Applies alternating layers of non-linear byte substitutions (S-Boxes) and linear diffusion mixing across the whole block simultaneously.
  - **Core Advantage:** Higher cryptographic parallelism and faster throughput compared to Feistel networks.
  - **Operational Requirement:** Every component layer (SubBytes, MixColumns) must be mathematically invertible for decryption.
  - **Representative Examples:** AES (Rijndael).

---

## 3. Algorithm Comparison (Zero-Table Hierarchy)

- **DES (Data Encryption Standard):**
  - Block Size: 64 bits.
  - Key Length: 56 bits effective (64-bit input with 8 parity bits dropped in PC-1).
  - Number of Rounds: 16 Feistel rounds.
  - Current Status: Insecure; brute-force breakable within hours (`2^56` keys).

- **Triple DES (3-DES / TDEA):**
  - Block Size: 64 bits.
  - Key Length: 168 bits (3 distinct keys) or 112 bits (2 distinct keys).
  - Formula: `Ciphertext = E_K3(D_K2(E_K1(Plaintext)))`.
  - Backward Compatibility: When `K_1 = K_2 = K_3`, `E(D(E(P))) = E(P)` (reverts to single DES).
  - Effective Security: 112 bits against Meet-in-the-Middle attacks.

- **AES (Advanced Encryption Standard):**
  - Block Size: 128 bits.
  - Key Lengths: 128 bits (10 rounds), 192 bits (12 rounds), 256 bits (14 rounds).
  - Round Operations: SubBytes, ShiftRows, MixColumns, AddRoundKey.
  - Current Status: NIST Gold Standard; secure against all practical attacks.

---

## 4. Worked Slide Exercises & Verified Solutions (Lecture Sample)

### Exercise 1.1: Cryptographic Property Identification (Slide 15)
- **Problem Statement:** Which cryptographic property ensures that changing a single bit in the plaintext produces an unpredictable, avalanche-like change in approximately half of the ciphertext bits?
- **Step-by-Step Rationale:**
  - 1. Confusion obscures relationships between key and ciphertext (non-linear S-Boxes).
  - 2. Diffusion spreads the influence of each plaintext bit across many ciphertext bits.
  - 3. The Avalanche Effect is the direct manifestation of high diffusion.
- **Verified Final Answer:** **Diffusion** (manifested via the Avalanche Effect).

### Exercise 1.2: Quantitative Risk Calculation - SLE & ALE (Slide 28)
- **Problem Statement:** A data center contains a database server cluster valued at 800,000 USD. Threat modeling estimates a power surge vulnerability with an Exposure Factor (EF) of 25%. Historical power records indicate a surge occurs once every 4 years (Annualized Rate of Occurrence ARO = 0.25). An industrial surge suppression system costs 15,000 USD/year to maintain. Calculate SLE, ALE, and evaluate whether the control is economically justified.
- **Step-by-Step Arithmetic:**
  - 1. Single Loss Expectancy (SLE):
    `SLE = Asset Value * Exposure Factor`
    `SLE = 800,000 USD * 0.25 = 200,000 USD`
  - 2. Annualized Rate of Occurrence (ARO):
    `ARO = 1 occurrence / 4 years = 0.25 per year`
  - 3. Annualized Loss Expectancy (ALE):
    `ALE = SLE * ARO`
    `ALE = 200,000 USD * 0.25 = 50,000 USD per year`
  - 4. Cost-Benefit Tradeoff Evaluation:
    `Annual Cost of Control = 15,000 USD/year`
    `Expected Annual Loss (ALE) = 50,000 USD/year`
    `Net Annual Savings = ALE - Cost of Control = 50,000 - 15,000 = 35,000 USD/year`
    Because `Cost of Control (15,000 USD) <= ALE (50,000 USD)`, the control is economically justified.
- **Verified Final Answer:** `SLE = 200,000 USD`, `ALE = 50,000 USD/year`. **Yes, purchase the system; net annual savings is 35,000 USD.**
