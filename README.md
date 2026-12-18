<div align="center">

<img src="./assets/mixtape-header.svg" alt="Cassette-style header with Lakshanasri's repositories as a tracklist and 52 weeks of contribution bars" width="100%">

<img src="./assets/liner-notes.svg?v=2" alt="Liner notes: name, short bio and avatar" width="100%">
<img src="./assets/side-b-tracks.svg" alt="Side B: top repositories" width="100%">

<a href="https://github.com/lakshanasri30-agal/Truthlens">Truthlens</a> ·
<a href="https://github.com/lakshanasri30-agal/Audiohope-AI">Audiohope-AI</a> ·
<a href="https://github.com/lakshanasri30-agal/Data-Analyser-for-Jwellery-main">Jewellery analytics</a> ·
<a href="https://github.com/lakshanasri30-agal/social-media-trend-prediction-dashboard">Trend prediction</a> ·
<a href="https://github.com/lakshanasri30-agal/FIXMYCITY">FIXMYCITY</a> ·
<a href="https://github.com/lakshanasri30-agal/Suprise-Planner">Surprise Planner</a>

<img src="./assets/genres.svg" alt="Genres: most-used programming languages" width="100%">

<img src="./assets/equalizer.svg" alt="Equalizer: 26 weeks of contributions with streak statistics" width="100%">

<a href="https://github.com/lakshanasri30-agal">GitHub</a> ·
<a href="https://www.linkedin.com/in/lakshana-sri-1223793a7/">LinkedIn</a> ·
<a href="https://truthlens-ashy-eight.vercel.app/">Truthlens (live)</a>

<sub>Mixtape: tracks are my repos, plays are my contributions. Cards are generated daily by GitHub Actions.</sub>

</div>

<br>

<details>
<summary><b>🔧 Under the hood: project blueprints, architecture matrix and skills</b></summary>

<br>

<a id="console"></a>

## 🖥️ System Console

> Click a command to expand the architecture behind each project.

<details>
<summary><code>$ inspect --project truthlens</code></summary>

<br>

**Truthlens** is an AI-powered verification and analysis web application, deployed on Vercel.

```text
 ┌──────────────┐    ┌──────────────┐    ┌──────────────┐    ┌──────────────┐
 │  User input  │───▶│  AI analysis │───▶│ Verification │───▶│   Web UI     │
 │  (browser)   │    │  & reasoning │    │   result     │    │  on Vercel   │
 └──────────────┘    └──────────────┘    └──────────────┘    └──────────────┘
```

<code>AI</code> <code>Web app</code> <code>Vercel</code>

<a href="https://truthlens-ashy-eight.vercel.app/"><kbd>&nbsp;🚀 Launch Live Vercel App&nbsp;</kbd></a>
<a href="https://github.com/lakshanasri30-agal/Truthlens"><kbd>&nbsp;📂 Source Repository&nbsp;</kbd></a>

</details>

<details>
<summary><code>$ inspect --project hearable-pwa</code></summary>

<br>

**Audio-Therapy Hearable Companion PWA**: a Progressive Web App that talks wirelessly to an ESP32-S3 with a MAX30102 biometric sensor and a PCM5102A DAC, giving real-time audio-therapy feedback.

```text
 ┌───────────┐   ┌──────────┐   ┌────────────────┐   ┌───────────┐   ┌────────────┐
 │ MAX30102  │──▶│ ESP32-S3 │──▶│ Web Bluetooth  │──▶│ React PWA │──▶│ PCM5102A   │
 │ biometric │   │ firmware │   │ (BLE)          │   │ Vite · TS │   │ DAC → audio│
 └───────────┘   └──────────┘   └────────────────┘   └───────────┘   └────────────┘
```

<code>React</code> <code>Vite</code> <code>TypeScript</code> <code>Tailwind CSS</code> <code>Web Bluetooth API</code> <code>ESP32-S3</code> <code>MAX30102</code> <code>PCM5102A</code>

<a href="https://github.com/lakshanasri30-agal?tab=repositories"><kbd>&nbsp;📂 Browse Repositories&nbsp;</kbd></a>

</details>

<details>
<summary><code>$ inspect --project fodguard</code></summary>

<br>

**FODGUARD**: an autonomous Foreign Object Debris (FOD) detection, collection and monitoring runway rover prototype.

```text
 PERCEPTION            NAVIGATION               ACTUATION
 ┌────────────┐       ┌────────────────┐       ┌──────────────────────┐
 │ ESP32-CAM  │──────▶│ ESP32 DevKit   │──────▶│ 4WD chassis          │
 │ (vision)   │       │ control logic  │       │ 4 soft flexible arms │
 └────────────┘       └───────▲────────┘       └──────────────────────┘
 ┌────────────┐               │
 │ Ultrasonic │───────────────┘      body: transparent acrylic
 │ sensors    │
 └────────────┘
```

<code>ESP32-CAM</code> <code>ESP32 DevKit</code> <code>Ultrasonic sensors</code> <code>4WD chassis</code> <code>Soft robotic arms</code> <code>C++ / Embedded</code>

<a href="https://github.com/lakshanasri30-agal?tab=repositories"><kbd>&nbsp;📂 Browse Repositories&nbsp;</kbd></a>

</details>

<details>
<summary><code>$ inspect --project focusforge</code></summary>

<br>

**FocusForge**: a student workload and task tracking system built in Zoho Creator with Deluge scripting.

```text
 ┌─────────────────┐     ┌──────────────────┐     ┌──────────────────────┐
 │ Student_Profile │◀───▶│  Task_Tracker    │◀───▶│  Workload_Settings   │
 └─────────────────┘     └────────┬─────────┘     └──────────────────────┘
                                  │
                         Deluge workflow scripts
                                  │
                                  ▼
                  task and workload views in Zoho Creator
```

<code>Zoho Creator</code> <code>Deluge</code> <code>Relational modules</code> <code>Workflow automation</code>

<a href="https://github.com/lakshanasri30-agal?tab=repositories"><kbd>&nbsp;📂 Browse Repositories&nbsp;</kbd></a>

</details>

<br>

<a id="matrix"></a>

## 🧬 Cyber-Physical Architecture Matrix

<table>
  <thead>
    <tr>
      <th align="left">System / Project</th>
      <th align="left">Input &amp; Sensing Layer</th>
      <th align="left">Core Intelligence / Logic</th>
      <th align="left">Output &amp; Interface</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><b>Truthlens</b></td>
      <td>User-submitted content via the web interface</td>
      <td>AI-powered verification and analysis</td>
      <td>Vercel-hosted web app · <a href="https://truthlens-ashy-eight.vercel.app/">live</a> · <a href="https://github.com/lakshanasri30-agal/Truthlens">repo</a></td>
    </tr>
    <tr>
      <td><b>Hearable Companion PWA</b></td>
      <td>MAX30102 biometric sensor</td>
      <td>ESP32-S3 firmware + React PWA over Web Bluetooth (BLE)</td>
      <td>Real-time audio-therapy feedback through a PCM5102A DAC · <a href="https://github.com/lakshanasri30-agal?tab=repositories">repos</a></td>
    </tr>
    <tr>
      <td><b>FODGUARD</b></td>
      <td>ESP32-CAM vision + ultrasonic sensors</td>
      <td>Autonomous perception and navigation on ESP32</td>
      <td>4WD motion and four soft robotic arms for debris collection · <a href="https://github.com/lakshanasri30-agal?tab=repositories">repos</a></td>
    </tr>
    <tr>
      <td><b>FocusForge</b></td>
      <td>Student profiles, tasks and workload settings</td>
      <td>Deluge scripting workflows</td>
      <td>Task and workload tracking in Zoho Creator · <a href="https://github.com/lakshanasri30-agal?tab=repositories">repos</a></td>
    </tr>
  </tbody>
</table>

<br>

<a id="modules"></a>

## 🧠 Neural & Silicon Knowledge Modules

<table>
  <tr>
    <td width="50%" valign="top">
      <b>🧠 AI &amp; Reasoning</b><br><br>
      <code>Neural Networks</code> <code>Logic</code> <code>Bayesian Networks</code> <code>Knowledge &amp; Reasoning</code> <code>Python</code>
      <details>
        <summary>What I use it for</summary>
        <br>Intelligent behaviour in Truthlens-style applications and decision logic that sits between sensors and interfaces.
      </details>
    </td>
    <td width="50%" valign="top">
      <b>🌐 Full-Stack &amp; Web</b><br><br>
      <code>TypeScript</code> <code>JavaScript</code> <code>React</code> <code>Vite</code> <code>Tailwind CSS</code> <code>Web Bluetooth</code> <code>Vercel</code> <code>Git</code>
      <details>
        <summary>What I use it for</summary>
        <br>Shipping deployed apps and PWAs, including browser-to-hardware links over BLE.
      </details>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <b>🤖 Embedded &amp; Robotics</b><br><br>
      <code>C++</code> <code>ESP32</code> <code>ESP32-CAM</code> <code>MAX30102</code> <code>PCM5102A</code> <code>Ultrasonic</code> <code>VLSI</code> <code>Computer Networks</code>
      <details>
        <summary>What I use it for</summary>
        <br>Sensing, actuation and wireless links in the hearable and the FODGUARD rover.
      </details>
    </td>
    <td width="50%" valign="top">
      <b>🗄️ Low-Code &amp; Databases</b><br><br>
      <code>Zoho Creator</code> <code>Deluge</code> <code>DBMS</code>
      <details>
        <summary>What I use it for</summary>
        <br>Relational module design and workflow automation, as in FocusForge.
      </details>
    </td>
  </tr>
</table>

<br>

<a id="alignment"></a>

## 🎯 Where My Work Connects

<sub>Engineering areas I admire, matched to work I have actually built. Nothing here is a claim of employment or partnership.</sub>

<table>
  <thead>
    <tr>
      <th align="left">Company</th>
      <th align="left">Their engineering world</th>
      <th align="left">My matching work</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td><b>Google</b></td>
      <td>AI, large-scale web and the open web platform</td>
      <td>AI-powered Truthlens on the web, plus a PWA that uses <code>Web Bluetooth</code> (a Chromium web API) with TypeScript and React</td>
    </tr>
    <tr>
      <td><b>Microsoft</b></td>
      <td>Developer tools, TypeScript, GitHub, applied AI</td>
      <td>TypeScript-first apps (Hearable PWA), Git and GitHub workflows, and an automated GitHub Actions pipeline in this very repo</td>
    </tr>
    <tr>
      <td><b>Zoho</b></td>
      <td>Business software and low-code (Zoho Creator, Deluge)</td>
      <td>FocusForge is built directly on <b>Zoho Creator with Deluge scripting</b> and relational modules</td>
    </tr>
    <tr>
      <td><b>NVIDIA</b></td>
      <td>AI computing, neural networks, edge and embedded AI</td>
      <td>Neural network coursework, sensor-to-model pipelines on ESP32 hardware (MAX30102, ESP32-CAM). GPU and CUDA work is not on my profile yet.</td>
    </tr>
  </tbody>
</table>

<br>

<a id="telemetry"></a>

## 📡 Live Telemetry

<sub>Generated by a stdlib-only Python script in GitHub Actions and refreshed daily from the public GitHub API. No third-party widgets.</sub>

<img src="./assets/oscilloscope-stats.svg" alt="Oscilloscope waveform of recent commit activity with repository count and top languages" width="100%">

<img src="./assets/system-status.svg" alt="System status card showing build focus, active repositories and last sync time" width="100%">

<br>

</details>
