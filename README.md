<!--
  Hello there. You opened the raw file, which is exactly what I would do too.
  If you are hiring, put the word raw in your email subject and I will know you looked.
  The images come from scripts/build_assets.py and the status section is rewritten
  every morning by .github/workflows/verify.yml.
-->

<div align="center">

<a href="https://pavankalyan-eta.vercel.app">
  <img src="assets/hero.svg" width="100%" alt="Pavankalyan Ghanta. I ship AI products people use, and I make them check their own work. Shipping the QUANTUM Health Coach inside the 100 Miles of Summer iOS and Android apps, used by 10,000+ subscribers today and rolling out to a 270,000 person community. The model proposes, code verifies, a person decides. Building across health, legal, retail, insurance, utilities, restaurants and more."/>
</a>

<br/>

<a href="https://pavankalyan-eta.vercel.app"><img src="https://img.shields.io/badge/Portfolio-0d1117?style=for-the-badge&logo=vercel&logoColor=white" alt="Portfolio"/></a>
<a href="https://www.linkedin.com/in/pavankalyan-ghanta-b20115200/"><img src="https://img.shields.io/badge/LinkedIn-0d1117?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"/></a>
<a href="mailto:gpavankalyan1102@gmail.com"><img src="https://img.shields.io/badge/Email_me-0d1117?style=for-the-badge&logo=gmail&logoColor=white" alt="Email me"/></a>
<a href="https://apps.apple.com/us/app/100milessummer/id6762247223"><img src="https://img.shields.io/badge/The_app_I_ship-0d1117?style=for-the-badge&logo=apple&logoColor=white" alt="The app I ship, on the App Store"/></a>

</div>

<br/>

## What I am shipping right now

I joined **100 Miles of Summer** to build the app. Then I pitched something nobody had asked for, an AI coach.

Today the **QUANTUM Health Coach** lives inside our iOS and Android apps. It is used by **10,000+ subscribers** and is rolling out in stages to the whole **270,000 person** community. I was the first person to bring AI into the company, and I built the coach end to end.

The part I am proudest of is underneath it.

- A sync pipeline that pulls activity from Apple Health, Garmin and other wearables and never loses a mile, even when the same walk arrives twice.
- A layer that checks every answer the coach writes before a member sees it. If an answer fails a check, a safe answer written in advance goes out instead.
- Onboarding and account linking that recover on their own when a wearable connection breaks.
- An ops console so the team spots a sync problem before a member does.
- An evaluation gate in CI that blocks a release if the coach gets worse.

```mermaid
flowchart LR
    W["Wearables"] --> S["Sync pipeline<br/>no lost miles"]
    S --> C["QUANTUM coach<br/>grounded in approved health content"]
    C --> V{"Checks every answer"}
    V -- "passes" --> M["Member"]
    V -- "fails" --> F["Safe answer<br/>written in advance"]
    F --> M
    E["Evaluation gate in CI"] -.-> C
```

<sub><a href="https://apps.apple.com/us/app/100milessummer/id6762247223">Get the app</a> · <a href="https://www.100milesofsummer.com">100milesofsummer.com</a> · <a href="https://100-mos-future-vision.vercel.app">My concept for where it goes next</a></sub>

<br/>

## Why I build in every industry

Exploring a new industry is honestly my favorite part of this work. I pick one I do not know yet, learn how it really runs, and look for the moment where things quietly go wrong. A price that never reaches the register. A payment that lands twice. A repair that closes on paper while the machine keeps failing. A contract quote that looks right and is not.

Then I build the product that catches it.

I vibe code the first version fast, because a working product teaches me more than any spec. Then I slow down and make it something people can trust. I always look at technology from the product side first. What would make this feel great to use? What feature would I want if I were the customer? I keep tinkering until the answer feels obvious.

Every product I build follows the same rule. **The model proposes. Code verifies. A person decides.** When the system cannot verify something, it says so out loud instead of guessing.

<br/>

## Case files

My four deepest builds. Each one is live, tested and documented down to the exact failure it was built to catch.

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/ghantapavan93/Utility-Connect---Move-Relay"><img src="assets/card-move-relay.svg" width="100%" alt="Move Relay, home services. A provider creates the order and the reply is lost. Retry blindly and the customer gets two. It refuses to guess, checks with the provider and recovers the order. Verdict: one order."/></a>
      <p align="center">
        <a href="https://utility-connect-move-relay.vercel.app/theater"><b>Try to break it</b></a> ·
        <a href="https://github.com/ghantapavan93/Utility-Connect---Move-Relay">Code</a> ·
        <a href="https://pavankalyan-eta.vercel.app/work/move-relay">Story</a>
      </p>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/ghantapavan93/Verity"><img src="assets/card-verity.svg" width="100%" alt="Verity, legal. A contract AI can quote the right passage and still reach the wrong conclusion. Code checks every quote against the contract, on a local model. Verdict: verified."/></a>
      <p align="center">
        <a href="https://github.com/ghantapavan93/Verity/blob/main/docs/CASEBOOK.md"><b>Read the casebook</b></a> ·
        <a href="https://github.com/ghantapavan93/Verity">Code</a> ·
        <a href="https://ivo.pavankg.dev">Live</a> <sub>while my laptop is on</sub>
      </p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/ghantapavan93/ShelfTrace"><img src="assets/card-shelftrace.svg" width="100%" alt="ShelfTrace, retail. The shelf label shows the new price and the register still charges the old one. It rolls prices out to a few stores first and stops until every channel agrees. Verdict: zone blocked."/></a>
      <p align="center">
        <a href="https://shelf-trace.vercel.app/vision/keynote"><b>Watch the keynote</b></a> ·
        <a href="https://github.com/ghantapavan93/ShelfTrace">Code</a>
      </p>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/ghantapavan93/Lullaby"><img src="assets/card-proof-layer.svg" width="100%" alt="Proof Layer, subscriptions. A parent paid for the plan and the camera still says subscribe. It finds the real reason access is missing, and a crash after payment never charges twice. Verdict: charged once."/></a>
      <p align="center">
        <a href="https://lullaby-rho.vercel.app"><b>Find the cause</b></a> ·
        <a href="https://github.com/ghantapavan93/Lullaby">Code</a>
      </p>
    </td>
  </tr>
</table>

<br/>

## The product shelf

One product for each industry I have explored. Click a tile to open it.

<table>
  <tr>
    <td width="33%"><a href="https://100-mos-future-vision.vercel.app"><img src="assets/shelf-future-vision.svg" width="100%" alt="Future Vision, fitness. My concept for where 100 Miles of Summer goes next, with live 3D and a coach that stays inside approved advice."/></a></td>
    <td width="33%"><a href="https://threshold-bice.vercel.app"><img src="assets/shelf-threshold.svg" width="100%" alt="Threshold, commerce. Replays shopper sessions and blocks a checkout offer change before it quietly reaches the wrong people."/></a></td>
    <td width="33%"><a href="https://revenue-signal-os-green.vercel.app"><img src="assets/shelf-revenue-signal.svg" width="100%" alt="Revenue Signal, marketing. Shows which ad leads became paying customers, and repairs the numbers when a tracking feed breaks."/></a></td>
  </tr>
  <tr>
    <td width="33%"><a href="https://efficast-vra.vercel.app"><img src="assets/shelf-efficast.svg" width="100%" alt="EfficastVRA, manufacturing. Checks that a factory line truly recovered after a repair, and reopens the case if it slips back."/></a></td>
    <td width="33%"><a href="https://github.com/ghantapavan93/EIP-Proto"><img src="assets/shelf-backstop.svg" width="100%" alt="Backstop, insurance. When a sales rule changes, finds every script and prompt that is now wrong, and shows the evidence."/></a></td>
    <td width="33%"><a href="https://canopyops-uvm.vercel.app"><img src="assets/shelf-canopyops.svg" width="100%" alt="CanopyOps, utilities. Proves tree trimming near power lines actually worked, even when the crew had no signal."/></a></td>
  </tr>
  <tr>
    <td width="33%"><a href="https://onemare.vercel.app"><img src="assets/shelf-daysheet.svg" width="100%" alt="Daysheet, equine. Runs the back office for a horse breeding business. Nothing gets billed until the rules allow it."/></a></td>
    <td width="33%"><a href="https://sicily-mu.vercel.app"><img src="assets/shelf-savy.svg" width="100%" alt="Savy Live Ops, restaurants. One calm view of a busy night that surfaces only the decisions the owner actually needs to make."/></a></td>
    <td width="33%"><a href="https://first-scene.vercel.app"><img src="assets/shelf-first-scene.svg" width="100%" alt="First Scene, dating. Picks the right first date setting for a matched pair, and says not this week when nothing fits."/></a></td>
  </tr>
  <tr>
    <td width="33%"><a href="https://value-shift.vercel.app"><img src="assets/shelf-value-shift.svg" width="100%" alt="Value Shift, engineering. Shows a firm whether a faster AI agent really pays off once fees, reviews and training are counted."/></a></td>
    <td width="33%"><a href="https://fan-flow-ai.vercel.app"><img src="assets/shelf-fanflow.svg" width="100%" alt="FanFlow AI, events. Turns a ticket into a personal arrival plan for the event. Rules decide and AI only explains."/></a></td>
    <td width="33%"><a href="https://github.com/ghantapavan93/Censys-Summarization-Agent"><img src="assets/shelf-censys.svg" width="100%" alt="Censys Agent, security. Turns huge internet scan files into a short brief on the riskiest exposed systems."/></a></td>
  </tr>
</table>

<br/>

## Where I have shipped

| Company | Role | What I built |
|---|---|---|
| **100 Miles of Summer** | Software Engineer, Full Stack AI<br/><sub>2026 to now</sub> | The iOS and Android apps, the wearable sync pipeline and the QUANTUM Health Coach. I work directly with the founders. |
| **Vosyn** | Machine Learning Intern<br/><sub>2025 to 2026</sub> | GPU inference for voice and video localization, and the multilingual evaluation gate every model release had to pass. |
| **Krowd Guide** | Founding Software Engineer<br/><sub>2025</sub> | Real time crowd safety detection and the operator dashboards used during live events. |
| **University of North Texas** | Research Assistant<br/><sub>2023 to 2025</sub> | Research assistants built on retrieval for students and faculty, plus mentoring students through their first AI projects. |

<br/>

## This page checks itself

Every morning a [GitHub Action](.github/workflows/verify.yml) visits every live product on this page and rewrites the line below. If something goes down, you will see it here before anyone emails me about it.

<!-- verify:start -->
<details>
<summary><b>🟡 Everything answered on the last check. A free tier host or two was slow to wake.</b> Open to see each one.</summary>

| Live product | Status |
|---|---|
| [Move Relay](https://utility-connect-move-relay.vercel.app/) <sub>`utility-connect-move-relay.vercel.app`</sub> | 🟢 up |
| [Verity](https://ivo.pavankg.dev/) <sub>`ivo.pavankg.dev`</sub> | 🟢 up |
| [ShelfTrace](https://shelf-trace.vercel.app/) <sub>`shelf-trace.vercel.app`</sub> | 🟢 up |
| [Proof Layer](https://lullaby-rho.vercel.app/) <sub>`lullaby-rho.vercel.app`</sub> | 🟢 up |
| [Future Vision](https://100-mos-future-vision.vercel.app/) <sub>`100-mos-future-vision.vercel.app`</sub> | 🟢 up |
| [Threshold](https://threshold-bice.vercel.app/) <sub>`threshold-bice.vercel.app`</sub> | 🟢 up |
| [Revenue Signal](https://revenue-signal-os-green.vercel.app/) <sub>`revenue-signal-os-green.vercel.app`</sub> | 🟢 up |
| [EfficastVRA](https://efficast-vra.vercel.app/) <sub>`efficast-vra.vercel.app`</sub> | 🟢 up |
| [CanopyOps](https://canopyops-uvm.vercel.app/) <sub>`canopyops-uvm.vercel.app`</sub> | 🟢 up |
| [Daysheet](https://onemare.vercel.app/) <sub>`onemare.vercel.app`</sub> | 🟡 slow to wake |
| [Savy Live Ops](https://sicily-mu.vercel.app/) <sub>`sicily-mu.vercel.app`</sub> | 🟢 up |
| [First Scene](https://first-scene.vercel.app/) <sub>`first-scene.vercel.app`</sub> | 🟢 up |
| [Value Shift](https://value-shift.vercel.app/) <sub>`value-shift.vercel.app`</sub> | 🟢 up |
| [FanFlow AI](https://fan-flow-ai.vercel.app/) <sub>`fan-flow-ai.vercel.app`</sub> | 🟢 up |
| [Portfolio](https://pavankalyan-eta.vercel.app/) <sub>`pavankalyan-eta.vercel.app`</sub> | 🟢 up |

</details>
<!-- verify:end -->

<sub>Verity runs a local model on my own laptop so contract text never leaves the machine. It is only live while that laptop is on.</sub>

<br/>

## What I build with

<p>
  <img src="https://skillicons.dev/icons?i=python,ts,react,nextjs,fastapi,postgres,redis,docker,kubernetes,aws,gcp,pytorch,kafka,terraform,githubactions,linux&perline=16" alt="Python, TypeScript, React, Next.js, FastAPI, PostgreSQL, Redis, Docker, Kubernetes, AWS, GCP, PyTorch, Kafka, Terraform, GitHub Actions, Linux"/>
</p>

For the AI layer I reach for LangGraph, LangChain, Ollama, the Claude and OpenAI APIs, pgvector, FAISS, Pydantic for structured output, and Langfuse with OpenTelemetry so I can see what the model actually did.

<br/>

<details>
<summary><b>Earlier work</b> from research labs and hackathons</summary>
<br/>

- [EagleEye AI](https://github.com/ghantapavan93/Eagle-Eye-AI) watches camera feeds, describes each scene in plain words and alerts responders. Built at GradInnoHack.
- [Speech Enhancement](https://github.com/ghantapavan93/Speech-Enhancement-Using-Deep-Learning-Techniques) removes background noise from speech fast enough for live calls. It comes from my published paper.
- [Episode Companion Agent](https://github.com/ghantapavan93/EPISODE-COMPANION-AGENT) lets listeners ask a podcast questions and get answers grounded in the episode.
- [Clinical Query Assistant](https://github.com/ghantapavan93/CLINICAL-QUERY-ASSISTANT-USING-RAG-AND-LLMS-) answers clinical questions from the source documents.
- [Smart Tutor AI](https://github.com/ghantapavan93/Smart-Tutor-AI-Clean) answers student questions from the course's own slides and notes.
- [Project H](https://www.projhealth.com) is a fitness app whose AI coach writes workout and meal plans around your goals.
- [Speech Quest](https://speechquest.vercel.app) is speech practice for people with speech impairments, in English and Spanish.

</details>

<details>
<summary><b>Sites I designed and shipped</b> for real businesses</summary>
<br/>

I also design and build cinematic marketing sites, from the motion to the deploy.
[The Christmas Light Guys](https://the-christmas-light-guys.vercel.app) ·
[Neon Neighbor](https://neon-neighbor.vercel.app) ·
[The Fridge Vending](https://the-fridge-vending.vercel.app) ·
[L&B Frontier House](https://github.com/ghantapavan93/L-and-B-Frontier-House)

</details>

<br/>

<div align="center">

**Every claim on this page links to something you can run.**<br/>
If one does not hold up, [open an issue](https://github.com/ghantapavan93/ghantapavan93/issues/new) and I will fix the product or delete the claim.

</div>
