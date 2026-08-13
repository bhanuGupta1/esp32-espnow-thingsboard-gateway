# Declaration of generative AI use

**Course:** IA736001 Internet of Things and Cloud Computing
**Student:** Bhanu Gupta
**Student ID:** [ REQUIRED — fill in ]
**Applies to:** Part 1 Case Study Analysis and Part 2 Project Portfolio

---

> **Read this before submitting.**
>
> This is a draft written to be accurate rather than flattering. Check it against your course's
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

**Written documents.** Both the project portfolio and this case study analysis were drafted
with AI assistance, including structure, technical explanation and prose. Figures and diagrams
were generated programmatically.

**Code review.** The firmware was submitted to an independent AI review (OpenAI Codex) on two
occasions. The first identified twelve issues, including a cross-task data race and several
inaccurate claims in the portfolio. The second reviewed the resulting changes and rejected the
proposed security mitigation as inadequate, which led directly to implementing ESP-NOW link
encryption.

**Debugging assistance.** Including diagnosis of the ESP-IDF 5.5 callback signature change,
the institutional Wi-Fi authentication realm, and the channel roam described in the portfolio.

### Where AI was not used
