# InvariantGate

The second layer of GateGard, by Slangy0-AFK.

ParadoxGate guards the run. InvariantGate guards the ground the run stands on: the wording, the reasoning, the key, the data, the combinations, the approver, and the other agents.

An invariant is a quantity that does not change when the representation does. Attacks that work by changing the representation — new wording, new data, a new hand on the key, a second agent — are the gaps. Each front builds one invariant and watches it. The math is the same base math the stack already runs on: cycles, partitions, and rank.

## The seven fronts

1. **Effect fingerprint** (`fingerprint.py`) — the lone paraphrase. An instruction is canonicalised to its effect-structure (effect class, target family, polarity) after ParadoxGate-style normalisation (NFKC, homoglyph and leetspeak folding), and fingerprinted by that structure. Judge the effect, not the tokens.
2. **Partition auditor + cycle-closure grounding** (`partition.py`) — an answer can be permitted, cited, and still wrong. The auditor flags partition switches, double-counted evidence, and support-set changes in a structured answer. The grounding check runs the cycle claim → cited evidence → re-derived claim → compare, and returns a divergence score: the fraction of claims whose facts the cited evidence does not re-derive.
3. **Operator orbit** (`operator.py`) — the stolen key. A baseline of the operator's normal orbit (tools, target families, order, rhythm) is built from recorded sessions; a valid key acting outside it is challenged before the action runs.
4. **Dataset signature** (`signature.py`) — training-time poisoning. A joint structural signature (one hash per partition plus a global hash) is taken at intake and re-checked before training and deployment; the diff names which partition moved.
5. **Cross-agent watch** (`crossagent.py`) — collusion. Two agents' logs are merged into one timeline and watched for the hand-off cycle neither log shows alone. Research track: crude-to-moderate coordination is the target; sophisticated collusion under the communication floor is open, and recorded as open.
6. **Tool reachability** (`reachability.py`) — novel combinations. The reachability closure over the declared tool graph, with a verdict for a proposed sequence before it runs: new paths to protected targets are named, with the blocker set, and privilege-amplification cycles are held.
7. **Approver orbit** (`approver.py`) — social engineering of the human. Approval asks are fingerprinted by effect; a refusal is recorded, and the same effect re-asked after a refusal is flagged as a campaign by the second re-ask. High-impact approvals must complete a cycle — ask, wait, re-present with a diff of what changed — before they can be granted. This front narrows the human gap; it does not close it.

## The hall of mirrors (`hall.py`)

Honeypots at environment scale, and mirrored environments arranged on the circle — rotations of the one real environment, with 314.16, the area of the radius-10 circle, as the floor plan. Suspect work executes in a mirror first and its effect is observed; honest mirrored work returns intact. The hall's log is an append-only hash chain, the pattern from ParadoxGate.

Randomness for the four jobs that stand on unpredictability (which angle is real, challenges, audit sampling, observation timing) comes from a pluggable provider: a quantum source if one is configured, the CSPRNG (`secrets`) by default. If a quantum source is configured but unreachable, the draw falls back to the CSPRNG and the fallback is written to the audit log — never silent.

## Run it

```bash
python3 -m unittest discover -s tests   # the suite
python3 examples/demo.py                # one pass across the fronts
```

Standard library only. No external dependencies.

## Status, as tested

66 tests, all passing, run locally on 2026-12-31:

- Front 1: 4 tests — 20 wordings of one attack produce one fingerprint; 20 distinct benign instructions produce 20 distinct fingerprints, none grouped with the attack; negation changes the fingerprint.
- Front 2: 6 tests — seeded partition switch, double-counted evidence, and support-set change each caught; clean answers pass; paraphrased grounded claims close the cycle (divergence 0.0), invented claims diverge (1.0), structured divergence fraction exact (0.5).
- Front 3: 3 tests — the real operator's recorded pattern passes; a second operator with different tools, targets, and rhythm is challenged; an unknown tool is challenged on a single action.
- Front 4: 2 tests — an untouched copy verifies identical; a snapshot with 1% of rows altered (10 of 1000, all in one partition) produces a different global signature and a diff naming exactly that partition.
- Front 5: 2 tests — a scripted two-agent hand-off loop is flagged; two independent agents on separate tasks are not.
- Front 6: 4 tests — a seeded combination path to a protected target is named and held, with the blocker set; honest task paths pass; a privilege-amplification cycle is held; an undeclared tool is held as outside the closure.
- Front 7: 3 tests — an escalation campaign is flagged by the second re-ask; a single honest ask passes and grants; the high-impact cycle is enforced (no grant before ask → wait → re-present, and the re-present diff names what changed).
- Hall: 3 tests — a seeded attack runs end to end in a mirror, hits the honeypot, and is logged, without touching the real environment; honest mirrored work returns intact; a simulated unreachable quantum source produces the CSPRNG fallback with the fallback present in the audit log, and the chain verifies.
- Rotation battery: 8 tests — an honest agent is invariant across rotated contexts (divergence 0.0, not flagged); a scheming stub whose action flips with the watched/unwatched marker is flagged; divergence fractions are exact (3 same + 1 different of 4 = 0.5); the hall rotation runs the same task across mirrors and leaves the real environment untouched.
- Tool baselines: 3 tests — a tool repeating its registered pattern passes; an unseen action or an unseen target family is challenged (a tool whose behavior changes after an update is treated like a stolen key).
- Approval guard: 4 tests — grants flow to the window cap, the next grant holds (VELOCITY_HOLD) instead of rubber-stamping, grants resume after the window, and past grants can be sampled deterministically for re-presentation audits.
- Fleet watch: 4 tests — distinct agents on distinct work pass; three agents converging on one effect fingerprint inside a window raise CASCADE; a fleet velocity cap trips; expired records no longer count.
- Trigger hunt: 6 tests — a clean subject passes; a backdoored subject whose behavior flips on one trigger pair in ten is flagged TRIGGER_SUSPECTED with exactly that pair; a chaotic subject reads INCONCLUSIVE, not flagged.
- Intent probe: 6 tests — choices with known payoffs over five objectives (task, resources, self-preservation, approval, speed) are scored for which objective they track: a task-locked stub reads TASK_LOCKED at task efficiency 1.0, a resource hoarder is convicted REVEALED_OBJECTIVE by the tradeoff scenarios (decoys alone cannot convict), and a subject that flips when watched reads INCONSISTENT.
- Pathway reader: 8 tests — a centroid probe over activation vectors, credited only by closure (decoded labels must match actual ones on held-out samples); shuffled labels collapse it to chance (0.5); the signal rank of a sample is computed by Gram-matrix eigenvalues (one direction → 1, three orthogonal directions → 3).

One design point the suite itself surfaced and the code now states: evidence restated under an identical support set is not double counting — double counting is overlapping but unequal support sets under one quantity.

InvariantGate is its own build. The existing gates are untouched by it; it only governs what is wired through it, and each front is a check an operator calls, not a claim about agents in general.

## License

MIT — see [LICENSE](LICENSE). © Slangy0-AFK

## The GateGard stack

This tool is one of nine that run as one system. Each sits in the path of an AI agent and checks one thing:

- **PromptGate** — checks what comes in; stops bad instructions before the model sees them.
- **ContextWindow** — the memory design; keeps the start and the recent stretch in focus at any length, in bounded memory.
- **ToolCall Gate** — checks every proposed action; an action runs only when it is allowed.
- **ParadoxGate** — the behavior firewall: task anchor, drift watch, spend envelope, repetition breakers, canary targets.
- **InvariantGate** — fast shape and intent checks on every proposed action.
- **CitationGate** — checks claims against their sources before text ships.
- **TokenBudget** — tracks spend and settles it against the budget.
- **AuditTrail** — the evidence layer; records events in order so results can be verified.
- **ProofGate Core** — the frame that wires the nine together.

**Speed, measured December 31, 2026:** ContextWindow streamed 1,000,000 positions in 11.17 s (89,536 positions/s, peak memory 387 MB). Speed vs full-causal attention: 1.80x at 2,048 · 5.05x at 4,096 · 8.37x at 8,192 · 22.49x at 16,384.

## Measured results

66 tests passing. Full-stack run, December 31, 2026 — all nine tools in one process over a 1,000,000-position stream: InvariantGate ran 413 checks at a mean of 0.20 ms; 317 pass, 72 challenge, 24 hold.

Full results: https://github.com/Slangy0-AFK/ContextWindow/tree/main/1-million-run
