# Privacy Policy

The wolfgang_rush plugin family — including this plugin — operates under a single, canonical privacy policy maintained at the publisher's marketplace repository.

**Canonical Privacy Policy:**
https://github.com/Wolfgangrush/wolfgang-rush-marketplace/blob/main/PRIVACY.md

Please refer to that document for the authoritative statement on data collection (none), data flow (local execution + Anthropic Claude API only), source-code transparency (MIT licensed, fully open), and professional-confidentiality considerations for advocates and law-firm users.

---

**Plain summary** (non-binding — the canonical document linked above governs):

1. This plugin does not collect, store, or transmit any user data to the Publisher.
2. The plugin runs locally inside the user's Claude Code installation.
3. Case documents you load are sent to the AI model you use (Anthropic's Claude API or Google's Gemini API, depending on how you invoke the plugin), and the model sees real names, numbers, and figures in those documents. For Anthropic Claude Code operation, see Anthropic's Privacy Policy: https://www.anthropic.com/legal/privacy
4. The `[Placeholder]` labels in `case-facts.md` are a drafting aid, **not** a privacy control — the placeholder-to-real-value mapping sits in `case-facts.md`, which downstream agents read. If confidentiality requires it, remove or mask client identifiers before loading documents (for example, by using the separate `pseudonymisation-gateway` repository by hand as an optional manual step).
5. The Publisher operates no server, telemetry, analytics service, or data-collection infrastructure of any kind in connection with this plugin.
6. Users handling privileged client material should make supply-of-content decisions consistent with Section 132 of the Bharatiya Sakshya Adhiniyam 2023 / Section 126 of the Indian Evidence Act 1872 and applicable bar-council confidentiality rules.

---

**Publisher:** Rushikesh R. Mahajan, publishing as wolfgang_rush
**Contact:** advrushikeshravindramahajan@gmail.com
**License:** MIT (see LICENSE in this repository)
