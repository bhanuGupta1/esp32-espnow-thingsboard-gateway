# Declaration of generative AI use

**Course:** IA736001 Internet of Things and Cloud Computing
**Student:** Roshan Aryal
**Student ID:** 1000123440
**Cohort:** Block 3, 2026
**Applies to:** Part 2 Project Portfolio (group)

Part 2 was produced jointly with **Bhanu Gupta (100012452)**, an equal 50/50 split. The Part 1
Case Study Analysis was Bhanu's individual work and is not covered by this declaration.

---

> **Read this before submitting.**
>
> **This draft was prepared from the shared project record, not from your own account of what
> you did.** Read every line and change anything that does not match your recollection before
> you sign it. Nobody else can attest to your conduct on your behalf.
>
> It is written to be accurate rather than flattering. Check it against your course's
> Responsible Use of AI guidelines — those govern, not this document — and against your own
> recollection. Edit anything that overstates or understates what happened.
>
> A declaration that minimises AI involvement is worse than no declaration at all. If a marker
> forms a different impression from the work itself, an understated disclosure becomes the
> problem rather than the AI use. The version below errs toward completeness for that reason.

---

## Statement

Generative AI (Claude, Anthropic) was used substantially in the production of this submission.
The specific division of work was as follows.

### Where AI was used

**Firmware.** The five Arduino sketches were written with AI assistance, including the ESP-NOW
packet structure, the deduplication logic, the MQTT integration, and the concurrency handling
between the Wi-Fi and application tasks.

**Written documents.** The project portfolio was drafted
with AI assistance, including structure, technical explanation and prose. Figures and diagrams
were generated programmatically.

**Code review.** The firmware was submitted to an independent AI review (OpenAI Codex) on two
occasions. The first identified twelve issues, including a cross-task data race and several
inaccurate claims in the portfolio. The second reviewed the resulting changes and rejected the
proposed security mitigation as inadequate, which led directly to implementing ESP-NOW link
encryption.

**Demonstration video.** The video was assembled with AI assistance from footage filmed by the
authors, and the on-screen subtitles were written by AI. The screen recordings of the
