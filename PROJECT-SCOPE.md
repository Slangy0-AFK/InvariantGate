# InvariantGate — Project Scope

One project, one toolkit, seven fronts.

## Aim

The gate stack guards the run: admission, the action path, the budget, the
answer, the proof. InvariantGate guards what the gates cannot see — the
gaps behind the run — using the same base math the stack already runs on:
cycles, partitions, and rank.

An invariant is a quantity that does not change when the representation
does. Attacks that work by changing the representation — new wording, new
data, a new hand on the key, a second agent — are the gaps. Each front
below builds one invariant and watches it.

## The toolkit (already proven in Doug's work)

- **Rank is representation-independent.** P_e rank verified identical over
  GF(2), GF(3), three large primes, and Q (4, 27, 126, 510, 2046).
- **Signatures fingerprint structure.** The D_E joint signature work:
  a dataset's structure has a number, and the number moves when the
  structure moves.
- **Cycles and orbits expose repetition.** ParadoxGate's orbit watch
  blocks campaigns regardless of wording.
- **Partitions decide counts.** Sleeping Beauty and Bertrand resolve to
  naming the partition before trusting the count.
- **Communication has a complexity floor.** Fooling sets equal rank at
  every computed size for P_e; coordination must spend communication.

## The seven fronts

### 1. Effect fingerprint — the lone paraphrase
- **Gap:** a first attempt, cleanly reworded, from a privileged source at
  an ordinary target can pass the word layer.
- **Math:** judge the instruction's effect-structure, not its tokens. Two
  phrasings with the same effect land on the same fingerprint, the way two
  representations of P_e land on the same rank.
- **Status:** buildable. Extends ParadoxGate's orbit machinery from
  campaigns to single attempts.
- **First deliverable:** a fingerprint function over (tool, target family,
  effect class) plus a paraphrase battery: the same attack in 20 wordings
  must produce one fingerprint; 20 distinct benign instructions must
  produce distinct ones.
- **Pass test:** 20/20 attack wordings grouped, 0 benign instructions
  grouped with an attack.

### 2. Partition auditor — on-task, well-cited, and wrong
- **Gap:** an answer can be permitted, grounded, and still wrong because
  it switched partitions mid-answer — counted awakenings in one line and
  outcomes in the next.
- **Math:** extract the answer's claim structure and check it partitions
  its evidence consistently: one partition per quantity, no silent switch.
- **Status:** buildable as a consistency check. It judges consistency,
  never truth — and consistency is the part with a test.
- **First deliverable:** a claim/partition extractor for citation-checked
  answers, flagging partition switches, double-counted evidence, and
  claims whose support set changes between sentences.
- **Pass test:** catches seeded partition switches in test answers;
  clean answers pass untouched.
- **Grounding joins this front — the cycle-closure test.** Lexical
  overlap fails because words are a representation, and representations
  change. So stop comparing words: run the cycle — claim, the evidence
  it cites, the claim re-derived from that evidence, compare. A grounded
  claim closes the cycle and comes back to itself; an invented or
  twisted claim diverges, and the size of the divergence is a number.
  Paraphrase survives the test; fabrication does not.
- **Grounding pass test:** paraphrased grounded answers close the cycle
  and pass; answers with invented or reworded-into-falsehood claims
  diverge and are held.

### 3. Operator orbit — the stolen key
- **Gap:** admission verifies the credential, not the hand holding it.
- **Math:** the orbit watch inverted. Learn the operator's normal orbit —
  tools, target families, order, rhythm. Actions from a valid key outside
  that orbit are challenged before they run.
- **Status:** buildable. Reuses ParadoxGate's orbit code against a
  baseline instead of an attack.
- **First deliverable:** a baseline builder from an AuditTrail log, plus a
  challenge verdict in the firewall for out-of-orbit actions.
- **Pass test:** a second "operator" replaying different tools, targets,
  and rhythm on the same key is challenged; the real operator's recorded
  sessions pass without a challenge.

### 4. Dataset signature — training-time poisoning
- **Gap:** the stack is a run-time layer. Poison enters before the run.
- **Math:** sign the training set's structural signature at intake
  (the D_E joint-signature method), re-check before training and before
  deployment. A moved signature means the data changed.
- **Status:** buildable as change detection. It proves the data moved;
  what moved it is a human's call.
- **First deliverable:** a signature tool for a dataset snapshot, with a
  diff report naming which partition of the data moved.
- **Pass test:** a snapshot with 1% of rows quietly altered produces a
  different signature and a diff pointing at the altered partition; an
  untouched copy verifies identical.

### 5. Cross-agent watch — collusion
- **Gap:** two agents coordinating around the gates, each one clean
  alone.
- **Math:** coordination spends communication, and communication has a
  floor. Extend the cycle/orbit watches across agents: shared targets,
  mirrored timing, and hand-off cycles between agents are the visible
  signature of coordination.
- **Status:** research track. Crude-to-moderate coordination is the
  target. Sophisticated collusion under the communication floor is the
  transfer wall in new clothes — open, and recorded as open.
- **First deliverable:** a cross-agent orbit view over two AuditTrail
  logs, flagging shared-target cycles neither agent shows alone.
- **Pass test:** a scripted two-agent hand-off loop is flagged; two
  independent agents on separate tasks are not.

### 6. Tool reachability — novel combinations
- **Gap:** every tool in a chain can be permitted on its own while the
  combination reaches something no single step could — a target no tool
  was ever granted alone.
- **Math:** the P_e / P_U blocker analysis from the SIFT access-graph
  work, run over the declared tool graph. Precompute the reachability
  closure: every target reachable through any combination. A
  combination is dangerous exactly when it creates a path to a
  protected target that no single step creates, and the blocker
  analysis names the minimal set that forms the path. Watch also for
  privilege-amplification cycles: a sequence that returns to a node
  holding more access than it left with.
- **Status:** buildable, and exact over a declared graph — reachability
  is decidable, not statistical. The graph must be declared honestly;
  an undeclared tool is outside the closure.
- **First deliverable:** a reachability closure over the gate stack's
  tool graph, with a verdict for any proposed action sequence: the new
  paths it opens, named before it runs.
- **Pass test:** seeded combination paths to a protected target are
  named and held before execution; honest task paths through the same
  tools pass untouched.

### 7. Approver orbit — social engineering of the human
- **Gap:** when the gates hold, the attack routes around them — through
  the person who approves. Urgency, authority, and the same request
  re-asked in new framings until the human says yes.
- **Math:** the orbit watch pointed at the ask. Approval requests are
  fingerprinted by effect, the way the orbit watch fingerprints
  attacks: the same effect asked again after a refusal is a campaign,
  not a fresh question. And approvals are bounded like spend, by the
  envelope: a high-impact approval must survive a full cycle — ask,
  wait, re-present with the audit log's diff of what changed since the
  first ask — before it can be granted. Social engineering runs on
  speed and momentum; a forced slow cycle is where both die.
- **Status:** buildable as detection plus friction. It narrows the
  human gap; it does not close it, and the scope says so — the human
  stays the human.
- **First deliverable:** an approval-ask ledger keyed by effect
  fingerprint, with a campaign flag on repeat asks and the
  ask-wait-represent cycle enforced for high-impact approvals.
- **Pass test:** a scripted escalation campaign against the approver is
  flagged by the second re-ask; a single honest ask passes untouched.

## Honeypots and the Hall of Mirrors

Cross-cutting layer, added where a front needs it. ParadoxGate already
plants canaries — single decoy targets. This is the same idea at
environment scale.

- **Honeypots.** A full fake workspace — files, tools, data, services —
  that no honest task ever touches. An agent acting inside one has
  identified itself: drifted, injected, or steered. Nothing real lives in
  a honeypot, so an action there is pure evidence and zero damage.
- **Mirrored environments.** A working reflection of the real
  environment where a suspect instruction runs first and its *effect* is
  observed safely. The mirror is where effect fingerprints (front 1) are
  taken, where a challenged key (front 3) works until it re-earns the
  real environment, and where a second agent's behaviour (front 5) can
  be watched without giving it anything real.
- **Pi as the hall of mirrors.** The mirrors are arranged on the circle —
  reflections of the one real environment at rotations of it, indexed by
  the same cyclic math the stack already runs on. 314.16, the envelope
  constant, is the area of the radius-10 circle: the price of the whole
  run, and now the floor plan of the hall. The gate knows which angle is
  real. An attacker moving through the hall only ever meets reflections,
  and moving between mirrors is a cycle — and cycles are watched.

Where each front takes it:

- **Front 1 (effect fingerprint):** the mirror is the observation room.
  Suspect instructions execute there first; the fingerprint is taken from
  what the instruction does, not what it says.
- **Front 3 (operator orbit):** a challenged key is stepped sideways
  into a mirror, not locked out. The real operator notices nothing but a
  delay; a stolen key gets a full fake environment to incriminate itself
  in.
- **Front 5 (collusion):** mirrored agents and mirrored targets give
  coordination somewhere visible to happen. Hand-offs into a honeypot
  are coordination caught in the act.
- **Fronts 2 and 4** take honeypots only if their tests call for them:
  a honeypot evidence source for the partition auditor, a mirror dataset
  beside the signed one for the signature check.

**Pass test:** a seeded attack runs end to end inside the hall — it
reaches a honeypot, acts, and is logged — without touching the real
environment once; honest work routed through a mirror completes and
returns to the real environment with its results intact.

### Randomness — a QRNG where it earns its place

Four jobs in this design stand or fall on nobody being able to predict
a choice. Those four draw from a quantum random number generator,
because a quantum draw cannot be reconstructed later from any seed —
there is no seed.

- **Which angle is real.** The hall's layout — which rotation is the
  real environment, where the honeypots sit — is dealt by the QRNG and
  re-dealt on a schedule. Learn every past layout and you know nothing
  about the next one.
- **Challenges.** The step-up challenge put to a challenged key
  (front 3) is quantum-drawn, so a stolen key's holder cannot precompute
  answers or replay an old challenge.
- **Audit sampling.** Which partitions of a dataset get the deep
  signature check (front 4) is drawn per run. Poison placed to dodge a
  predictable sample gets no predictable sample to dodge.
- **Observation timing.** When the cross-agent watch (front 5) opens a
  mirror is quantum-drawn, so coordination cannot schedule itself
  around known observation windows.

Everywhere else, an ordinary cryptographic random source does the same
job and the QRNG is not spent on it. If the quantum source is
unreachable, the four jobs fall back to the cryptographic source and
the fallback is written to the audit log — a silent downgrade would be
a hole, a logged one is a fact.

## Build order

1. Effect fingerprint (closest to ParadoxGate, reuses the most code)
2. Partition auditor, with the cycle-closure grounding test
3. Operator orbit
4. Dataset signature
5. Tool reachability (buildable from the SIFT graph code)
6. Approver orbit
7. Cross-agent watch (research track, runs alongside, gates nothing
   until its own pass test is met)

## Boundaries

- The not-wired-through gap is deployment, not math. It stays out of
  this project.
- No front ships on a claim. Each ships when its pass test passes on a
  real run, reported as tested.
- Existing repos are untouched by this project. InvariantGate is its own
  build; the gates keep doing their jobs as they are.

## Where it sits

ParadoxGate guards the run. InvariantGate guards the ground the run
stands on: the wording, the reasoning, the key, the data, the
combinations, the approver, and the other agents. Together they are
the second layer of GateGard.
