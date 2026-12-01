# Anthropic's lattice-cryptography papers (30 November 2026)

Status: research note. Sources are primary (the X post, the CIRG statement, and Anthropic's
`formal-math` repository/papers). Nothing here is a product or model release.

## What was released

Anthropic published **four theoretical papers on lattice cryptography** and a **Lean 4
formalization** of their results. The announcement says the results were found using unreleased
Claude models; the repository README says the results were discovered by an internal research
Claude model and the formalization was written by AI models.

- Announcement: <https://x.com/AnthropicAI/status/2127538548119339339> (30 Nov 2026, 23:01 UTC)
- Papers + formalization: <https://github.com/anthropics/formal-math/tree/main/lattices>
- Repository notice: "Research artifact. Not maintained and not accepting contributions."
- Outside assessment: <https://cirg.org/statements/1/> (Cryptography Incident Review Group,
  30 Nov 2026)

Timeline: Anthropic says it shared the draft results with outside cryptographers and the US
government; CIRG dates that sharing to 16 November 2026. The public papers and CIRG statement
followed on 30 November 2026.

The four papers:

1. **Galactic quasi-polynomial quantum algorithms for integral and module lattices.**
   Quasi-polynomial-time quantum algorithms for several lattice problems; the main tool samples
   discrete Gaussians on duals of integral lattices. For module lattices of polylogarithmic rank
   over power-of-two cyclotomic rings it approximates SVP, SIVP and CVP within a factor linear in
   the dimension, and solves random search Module-LWE for suitable polynomial moduli. The paper
   itself calls the algorithms "galactic": asymptotic bounds, not practical for ML-KEM or ML-DSA
   parameter sets.
2. **Approximate search SVP reduces to SIS and SIVP and, quantumly, to LWE and GapSVP.**
   Extends Ajtai/Regev-style worst-case-to-average-case reductions to Gaussian widths below the
   smoothing parameter; classical reductions to SIS and quantum reductions to LWE/GapSVP.
3. **A converse of the dual attack, and a quantum equivalence of SIVP and LWE at small noise
   rates.** Proves a converse of the dual attack and relates the IND-CPA security of Regev's
   LWE encryption to worst-case quantum hardness of search CVP, plus a SIVP/LWE equivalence at
   small noise rates.
4. **Public-key encryption from GapSVP within Õ(n), classically: an adaptive reduction to decision
   LWE in dimension kn with exponential modulus.** Two classical reductions from GapSVP to
   decision LWE, improving the approximation factor relative to prior published polynomial-time
   reductions.

## The actual claim (careful wording)

The headline is **not** "ML-KEM/ML-DSA are broken". The precise claim:

- One paper gives a quantum algorithm that, **in theory**, solves some of the math problems behind
  two NIST post-quantum standards, **ML-KEM and ML-DSA**, asymptotically faster than previously
  known methods.
- The speed-up applies to **very large key sizes**, much larger than real deployments.
- For real-world parameter sizes the method is **dramatically slower** than existing methods.
- Anthropic says it tested whether the method could be extended to a practical threat to deployed
  schemes and it could not.
- Anthropic still considers ML-KEM and ML-DSA two of the strongest available public-key
  algorithms, but says the result **lowers long-term confidence in structured lattices**.
- The other three papers **raise confidence in unstructured lattices**, according to Anthropic.

CIRG's independent assessment adds the concrete picture:

- The attack is a **quantum quasi-polynomial-time** algorithm for certain module-lattice problems,
  including some Ring- and Module-LWE versions.
- Applied to ML-KEM and ML-DSA it needs **vastly more computation** than the best previously known
  attacks; those attacks are already far beyond practical reach. CIRG calls the new cost
  "galactic".
- For ML-KEM-512 and ML-DSA-44, even `2^1000` quantum operations would be far below the attack's
  estimated cost, even under assumptions favourable to the attacker.
- The improvement is **asymptotic**: it applies as the degree `n` of each structured component
  grows. ML-KEM and ML-DSA increase security by increasing the rank `k` while keeping `n = 256`
  fixed.
- Anthropic reported no improvement in classical attacks on mainstream lattice cryptosystems, and
  no improvement in quantum attacks on unstructured lattices. CIRG's assessment does not dispute
  that finding.

## Why it matters

It is a **cryptanalysis research result**, not an incident:

- It changes the asymptotic security story for structured lattices, especially module lattices.
- It does not change the practical security of current ML-KEM/ML-DSA deployments.
- It is a signal to keep cryptographic agility: do not assume today's structured-lattice
  parameters are the final answer for decades.
- It strengthens the case for **hybrid** schemes and **diverse** mathematical foundations.
- It is also a notable example of AI-assisted mathematical research: the papers were found by an
  internal Claude model, and the proofs were formalized in Lean 4 with AI-written formalization.
  That does not make the result correct by itself; the formalization is evidence, not peer review.

## Formalization: what was actually checked

The repository says the Lean 4 formalization covers:

- 132 main theorem statements in `PaperDefs/`, checked by Comparator.
- 190 intermediate/further statements in `PaperDetails/`, checked by Comparator.
- 63 theorems about the machine/resource model in `Challenge/Machine.lean`.
- The papers' lemmas and explicit programs in `proof/QLStatement/` and `proof/QL/`, checked by
  `lake build`.

Caveats stated by the repository itself:

- Running times count machine steps, so some bounds differ from the printed ones by logarithmic
  factors.
- Some subroutines omitted in the papers are replaced by the authors' own.
- Two remarks (one heuristic, one with open questions) are not formalized; Remark 7.17 of paper 4
  is conditional on an open question, as in the paper.
- `docs/departures.md` lists differences between the Lean statements and the text.
- Build: roughly an hour on 12 cores with 12 GB RAM and 21 GB disk (plus Comparator runs).
- "What a reader has to trust" includes that the formal statements actually say what the papers
  say; AI readers compared them with the text. Human review is still the right next step.

## CIRG recommendations

The Cryptography Incident Review Group recommends:

1. **Continue the post-quantum transition.** The reported attack is far from compromising current
   NIST standards; delaying keeps reliance on systems that are easier to break with quantum
   resources.
2. Choose the **highest security level** each application can support.
3. Use **hybrids** combining different mathematical foundations and design **agile** systems so a
   scheme can be replaced quickly.
4. Ask NIST and other bodies to **standardize additional diverse public-key cryptosystems**, even
   at some efficiency cost.
5. Frontier AI labs should work with cryptographers, share what they tried, which systems resisted,
   and how much effort each attack took.

## What this means for this setup

- No immediate action for TLS, SSH, VPNs, password managers or the brain/T3 stack.
- Do not rotate keys because of this announcement; there is no practical break.
- If/when you deploy post-quantum cryptography, prefer hybrid X25519+ML-KEM or similar, keep
  crypto agility, and follow NIST/implementation guidance rather than panic headlines.
- Track follow-up work: CIRG expects the attack may be improved, and the key question is whether
  improvements reduce concrete costs for deployed parameters. The papers are new; independent
  cryptanalysis is the thing to watch.

## Sources (verified)

- X announcement: <https://x.com/AnthropicAI/status/2127538548119339339>
- CIRG statement: <https://cirg.org/statements/1/>
- Repository: <https://github.com/anthropics/formal-math/tree/main/lattices>
- README: <https://raw.githubusercontent.com/anthropics/formal-math/main/lattices/README.md>
- Paper 1: <https://raw.githubusercontent.com/anthropics/formal-math/main/lattices/papers/01-quasi-polynomial-quantum-algorithms.pdf>
- Paper 2: <https://raw.githubusercontent.com/anthropics/formal-math/main/lattices/papers/02-search-svp-to-sis-and-lwe.pdf>
- Paper 3: <https://raw.githubusercontent.com/anthropics/formal-math/main/lattices/papers/03-converse-of-the-dual-attack.pdf>
- Paper 4: <https://raw.githubusercontent.com/anthropics/formal-math/main/lattices/papers/04-pke-from-gapsvp-classical.pdf>
- NIST PQC standards context: FIPS 203 (ML-KEM) <https://csrc.nist.gov/pubs/fips/203/final>,
  FIPS 204 (ML-DSA) <https://csrc.nist.gov/pubs/fips/204/final> — background only; NIST has not
  changed its guidance in this announcement.
